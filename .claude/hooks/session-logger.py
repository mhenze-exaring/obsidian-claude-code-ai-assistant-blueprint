#!/usr/bin/env python3
"""
Session Logger Hook - Simplified, reads everything from Transcript.

Architecture:
- SessionStart: Recovery if previous session didn't end cleanly
- UserPromptSubmit: Log PREVIOUS turn (from Transcript)
- SessionEnd: Log LAST turn (from Transcript), delete active-session
"""
import sys
import os
import json
from pathlib import Path

HOOKS_DIR = Path(__file__).parent
ACTIVE_SESSION_FILE = HOOKS_DIR / '.active-session'

sys.path.insert(0, str(HOOKS_DIR.parent / 'lib'))
from queue_manager import enqueue_turn
from transcript_parser import extract_last_turn


def start_worker_if_needed():
    """Starts worker if not already running."""
    import subprocess

    pid_file = HOOKS_DIR / '.log-worker.pid'
    if pid_file.exists():
        try:
            os.kill(int(pid_file.read_text().strip()), 0)
            return  # Already running
        except (OSError, ValueError):
            pass

    subprocess.Popen(
        [sys.executable, str(HOOKS_DIR / 'log-worker.py')],
        start_new_session=True,
        stdout=open(os.devnull, 'w'),
        stderr=open('/tmp/log-worker.err', 'a'),
    )


def handle_session_start(data: dict):
    """Recovery if previous session didn't end cleanly."""
    # Recovery: Check if previous session ended uncleanly
    if ACTIVE_SESSION_FILE.exists():
        try:
            prev = json.loads(ACTIVE_SESSION_FILE.read_text())
            prev_transcript = prev.get("transcript_path", "")
            prev_session_id = prev.get("session_id", "")[:8]

            # Recover last turn of previous session
            if prev_transcript:
                turn = extract_last_turn(prev_transcript)
                if turn:
                    enqueue_turn(turn, prev_session_id, is_session_end=True)
        except Exception:
            pass
        finally:
            ACTIVE_SESSION_FILE.unlink(missing_ok=True)

    # Register new session
    session_info = {
        "session_id": data.get("session_id", ""),
        "transcript_path": data.get("transcript_path", "")
    }
    ACTIVE_SESSION_FILE.write_text(json.dumps(session_info))

    start_worker_if_needed()


def handle_user_prompt_submit(data: dict):
    """Log last complete turn from Transcript.

    The new user prompt is NOT yet in the Transcript (hook fires before),
    so the last turn in the Transcript is the completed previous one.
    """
    session_id = data.get("session_id", "")[:8]
    transcript = data.get("transcript_path", "")

    turn = extract_last_turn(transcript)
    if turn:
        enqueue_turn(turn, session_id, is_session_end=False)
        start_worker_if_needed()


def handle_session_end(data: dict):
    """Log last turn from Transcript, clean up active-session."""
    session_id = data.get("session_id", "")[:8]
    transcript = data.get("transcript_path", "")

    # Log last complete turn
    turn = extract_last_turn(transcript)
    if turn:
        enqueue_turn(turn, session_id, is_session_end=True)
        start_worker_if_needed()

    # Session ended cleanly - delete marker
    ACTIVE_SESSION_FILE.unlink(missing_ok=True)


def main():
    data = json.load(sys.stdin)
    event = data.get("hook_event_name", "")

    handlers = {
        "SessionStart": handle_session_start,
        "UserPromptSubmit": handle_user_prompt_submit,
        "SessionEnd": handle_session_end,
    }

    if handler := handlers.get(event):
        handler(data)

    sys.exit(0)


if __name__ == "__main__":
    main()
