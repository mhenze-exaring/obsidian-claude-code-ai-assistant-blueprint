#!/usr/bin/env python3
"""
Queue Worker - processes log entries asynchronously.
Terminates after 10s idle.
"""
import sys
import os
import time
from pathlib import Path
from datetime import datetime

HOOKS_DIR = Path(__file__).parent

# Register PID
PID_FILE = HOOKS_DIR / '.log-worker.pid'
PID_FILE.write_text(str(os.getpid()))

sys.path.insert(0, str(HOOKS_DIR.parent / 'lib'))
from queue_manager import get_pending_items, mark_done, cleanup_done_items
from haiku_summarizer import summarize_turn

LOG_BASE = HOOKS_DIR.parent.parent / 'Agent' / 'Logs'


def get_log_path():
    now = datetime.now()
    log_dir = LOG_BASE / f"{now:%Y}" / f"{now:%m - %b}" / f"KW {now:%V}"
    log_dir.mkdir(parents=True, exist_ok=True)
    return log_dir / f"{now:%Y-%m-%d-%A}.md", now


def prepend_to_file(log_file: Path, content: str):
    """Prepends content at the beginning of the file, after any frontmatter."""
    # Content must end with blank line (Obsidian callout separation)
    content = content.rstrip('\n') + '\n\n'

    if not log_file.exists():
        log_file.write_text(content)
        return

    existing = log_file.read_text()

    # Recognize and preserve frontmatter (--- ... ---)
    if existing.startswith('---\n'):
        # Find end of frontmatter
        end_idx = existing.find('\n---\n', 4)
        if end_idx != -1:
            frontmatter = existing[:end_idx + 5]  # incl. closing ---\n
            body = existing[end_idx + 5:].lstrip('\n')
            log_file.write_text(f"{frontmatter}\n{content}{body}")
            return

    # No frontmatter: prepend
    log_file.write_text(f"{content}{existing}")


def process_item(item):
    """Processes a queue entry."""
    turn = {
        "user": {
            "content": item.user_content,
            "timestamp": item.user_timestamp
        },
        "assistant": {
            "content": item.assistant_content,
            "tools": item.assistant_tools,
            "timestamp": item.assistant_timestamp
        }
    }

    summary = summarize_turn(turn)
    log_file, now = get_log_path()

    # Session end: separator after entry (gets prepended, so separator on top)
    if item.is_session_end:
        content = f"---\n\n{summary}"
    else:
        content = summary

    prepend_to_file(log_file, content)


def main():
    idle_count = 0

    while idle_count < 10:
        items = get_pending_items()

        if not items:
            idle_count += 1
            time.sleep(1)
            continue

        idle_count = 0
        for item in items:
            try:
                process_item(item)
                mark_done(item.id)
            except Exception as e:
                print(f"Error: {item.id}: {e}", file=sys.stderr)

        cleanup_done_items()

    PID_FILE.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
