"""Extracts turns (User+Assistant pairs) from Claude Transcript JSONL."""
import json
from pathlib import Path
from typing import Dict, Any, Optional, List


def extract_last_turn(transcript_path: str) -> Optional[Dict[str, Any]]:
    """
    Extracts the last complete turn (User-Prompt + Assistant-Response).

    Returns:
        {
            "user": {"content": str, "timestamp": str},
            "assistant": {"content": str, "tools": list, "timestamp": str}
        }
        or None if no complete turn found.
    """
    if not transcript_path or not Path(transcript_path).exists():
        return None

    lines = Path(transcript_path).read_text().splitlines()

    # Go backwards, collect Assistant content until User prompt
    assistant_texts: List[str] = []
    assistant_tools: List[str] = []
    assistant_timestamp: Optional[str] = None
    user_content: Optional[str] = None
    user_timestamp: Optional[str] = None

    found_assistant = False

    for line in reversed(lines):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
        except Exception:
            continue

        entry_type = entry.get("type")

        # Skip non-message types
        if entry_type not in ("user", "assistant"):
            continue

        if entry_type == "assistant":
            found_assistant = True
            content = entry.get("message", {}).get("content", [])
            timestamp = entry.get("timestamp")

            for item in content:
                if item.get("type") == "text":
                    assistant_texts.insert(0, item.get("text", ""))
                    if timestamp and not assistant_timestamp:
                        assistant_timestamp = timestamp
                elif item.get("type") == "tool_use":
                    assistant_tools.insert(0, item.get("name", "unknown"))

        elif entry_type == "user" and found_assistant:
            # User message found - this is the prompt for this response
            message = entry.get("message", {})
            content = message.get("content", "")

            # Content can be string or array
            if isinstance(content, str):
                user_content = content
            elif isinstance(content, list):
                # First text element or skip tool_result
                for item in content:
                    if isinstance(item, str):
                        user_content = item
                        break
                    elif isinstance(item, dict) and item.get("type") == "text":
                        user_content = item.get("text", "")
                        break
                # If only tool_results: not a real user prompt
                if not user_content:
                    continue

            user_timestamp = entry.get("timestamp")
            break  # Complete turn found

    if not user_content or not found_assistant:
        return None

    return {
        "user": {
            "content": user_content,
            "timestamp": user_timestamp
        },
        "assistant": {
            "content": "\n".join(assistant_texts),
            "tools": assistant_tools,
            "timestamp": assistant_timestamp
        }
    }

