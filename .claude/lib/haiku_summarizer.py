"""Summarizer for Session Logging - configurable."""
import json
import subprocess
from typing import Dict, Any
from datetime import datetime
from pathlib import Path

# =============================================================================
# CONFIGURATION
# =============================================================================
# Possible values:
#   "api"      - Anthropic API directly (requires ANTHROPIC_API_KEY)
#   "worker"   - Claude Code Worker with Haiku model (uses corporate account)
#   "fallback" - Rule-based formatting only (no LLM)
SUMMARIZER_MODE = "worker"

# =============================================================================

PROMPT_TEMPLATE = """Summarize this step. Output ONLY the summary, no introduction:

> [!question] {user_time}
> {{Brief summary of user request}}

> [!answer] {duration}
> {{1-3 sentence summary with results}}
> - Bullet only if multiple separate results
> - References inline: "File [[path]] created" or "see [Docs](url)"

Rules: Blank line between callouts, result-focused, match user's language, no tool names, ONLY output the format.

Step:
{step_content}"""


def _calculate_timing(step: Dict[str, Any]) -> tuple[str, str]:
    """Calculates user time (HH:MM) and thinking duration from step data."""
    user = step.get('user', {})
    assistant = step.get('assistant', {})

    # User time: from step.user.timestamp (local time from hook)
    user_ts = user.get('timestamp', '')
    user_time = "??:??"
    user_dt = None

    if user_ts:
        try:
            user_dt = datetime.fromisoformat(user_ts.replace('Z', '+00:00'))
            # Format local time
            local_dt = user_dt.astimezone()
            user_time = local_dt.strftime("%H:%M")
        except Exception:
            pass

    # Assistant time: from step.assistant.timestamp (UTC from Transcript)
    assistant_ts = assistant.get('timestamp', '')
    duration = "?s"

    if user_dt and assistant_ts:
        try:
            assistant_dt = datetime.fromisoformat(assistant_ts.replace('Z', '+00:00'))
            diff_seconds = (assistant_dt - user_dt).total_seconds()
            if diff_seconds > 0:
                if diff_seconds < 60:
                    duration = f"{int(diff_seconds)}s"
                elif diff_seconds < 3600:
                    mins = int(diff_seconds // 60)
                    secs = int(diff_seconds % 60)
                    duration = f"{mins}m {secs}s" if secs else f"{mins}m"
                else:
                    hours = int(diff_seconds // 3600)
                    mins = int((diff_seconds % 3600) // 60)
                    duration = f"{hours}h {mins}m" if mins else f"{hours}h"
        except Exception:
            pass

    return user_time, duration


def summarize_turn(turn: Dict[str, Any]) -> str:
    """
    Summarizes a turn based on SUMMARIZER_MODE.

    Args:
        turn: {"user": {"content", "timestamp"}, "assistant": {"content", "tools", "timestamp"}}
    """
    if SUMMARIZER_MODE == "api":
        return _summarize_api(turn)
    elif SUMMARIZER_MODE == "worker":
        return _summarize_worker(turn)
    else:
        return _format_fallback(turn)


# Alias for backwards compatibility
summarize_step = summarize_turn


def _prepare_step_content(step: Dict[str, Any]) -> str:
    """Extracts relevant content for the summarizer."""
    user = step.get('user', {})
    assistant = step.get('assistant', {})

    content = {
        "user_prompt": user.get('content', ''),
        "assistant_response": assistant.get('content', ''),
        "tools_used": assistant.get('tools', [])
    }
    return json.dumps(content, ensure_ascii=False, indent=2)


def _summarize_api(turn: Dict[str, Any]) -> str:
    """Summarizes via Anthropic API directly."""
    try:
        import anthropic
        client = anthropic.Anthropic()

        user_time, duration = _calculate_timing(turn)
        step_content = _prepare_step_content(turn)

        response = client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=512,
            messages=[{"role": "user", "content": PROMPT_TEMPLATE.format(
                user_time=user_time,
                duration=duration,
                step_content=step_content
            )}]
        )
        return response.content[0].text

    except Exception as e:
        return _format_fallback(turn, f"API error: {e}")


def _summarize_worker(turn: Dict[str, Any]) -> str:
    """Summarizes via Claude Code Worker (uses corporate account)."""
    try:
        # Path to worker script
        lib_dir = Path(__file__).parent
        vault_root = lib_dir.parent.parent
        worker_script = vault_root / ".claude" / "workers" / ".shared" / "run-worker.sh"

        if not worker_script.exists():
            return _format_fallback(turn, "Worker script not found")

        # Pre-calculate timing
        user_time, duration = _calculate_timing(turn)
        step_content = _prepare_step_content(turn)

        # Prompt for worker with pre-formatted values
        prompt = PROMPT_TEMPLATE.format(
            user_time=user_time,
            duration=duration,
            step_content=step_content
        )

        # Call worker with Haiku model (8 turns: minimal)
        # --log-name summarizer: All summarizer calls go to one shared log
        result = subprocess.run(
            [str(worker_script), "summarizer", "--model", "haiku", "--max-turns", "8", "--log-name", "summarizer", prompt],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=str(vault_root)
        )

        if result.returncode != 0:
            return _format_fallback(turn, f"Worker error: {result.stderr[:100]}")

        # Output is now directly the final text (via extract-result.jq)
        output = result.stdout.strip()

        # Find the final output after "📤 RESULT:" marker
        result_marker = "📤 RESULT:"
        if result_marker in output:
            # Everything after the marker is the result
            summary = output.split(result_marker, 1)[1].strip()
            if summary:
                return summary

        # Fallback: No result marker found
        return _format_fallback(turn, "No result marker in output")

    except subprocess.TimeoutExpired:
        return _format_fallback(turn, "Worker timeout")
    except Exception as e:
        return _format_fallback(turn, f"Worker exception: {e}")


def _format_fallback(turn: Dict[str, Any], error: str = "") -> str:
    """Rule-based fallback without LLM."""
    user = turn.get('user', {})
    assistant = turn.get('assistant', {})

    user_time, duration = _calculate_timing(turn)

    user_content = user.get('content', '')[:100]
    if len(user.get('content', '')) > 100:
        user_content += "..."

    assistant_content = assistant.get('content', '')[:200]
    if len(assistant.get('content', '')) > 200:
        assistant_content += "..."

    result = f"> [!question] {user_time}\n> {user_content}\n\n"
    result += f"> [!answer] {duration}\n> {assistant_content}"

    tools = assistant.get('tools', [])
    if tools:
        result += f"\n- Tools: {', '.join(tools[:5])}"

    if error:
        result += f"\n\n_(Fallback: {error})_"

    return result


# Alias for backwards compatibility
format_step_fallback = _format_fallback
