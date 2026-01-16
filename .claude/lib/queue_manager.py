"""Queue operations for Session Logger."""
import json
import fcntl
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Any, Optional
import uuid

QUEUE_FILE = Path(__file__).parent.parent / 'hooks' / '.log-queue.jsonl'


@dataclass
class QueueItem:
    """A turn (User+Assistant) in the queue."""
    id: str
    queued_at: str  # When written to queue
    session_id: str
    is_session_end: bool
    # Turn data directly embedded
    user_content: str
    user_timestamp: str
    assistant_content: str
    assistant_tools: List[str]
    assistant_timestamp: str
    status: str = "pending"

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_json(cls, line: str) -> 'QueueItem':
        data = json.loads(line)
        return cls(**data)


def enqueue_turn(turn: Dict[str, Any], session_id: str, is_session_end: bool = False) -> str:
    """
    Adds a turn to the queue.

    Args:
        turn: {"user": {"content", "timestamp"}, "assistant": {"content", "tools", "timestamp"}}
        session_id: Session ID (first 8 characters)
        is_session_end: Whether this is the last turn of the session
    """
    user = turn.get("user", {})
    assistant = turn.get("assistant", {})

    item = QueueItem(
        id=uuid.uuid4().hex[:8],
        queued_at=datetime.now().isoformat(),
        session_id=session_id,
        is_session_end=is_session_end,
        user_content=user.get("content", ""),
        user_timestamp=user.get("timestamp", ""),
        assistant_content=assistant.get("content", ""),
        assistant_tools=assistant.get("tools", []),
        assistant_timestamp=assistant.get("timestamp", ""),
    )

    QUEUE_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(QUEUE_FILE, 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(item.to_json() + '\n')
        fcntl.flock(f, fcntl.LOCK_UN)

    return item.id


def get_pending_items() -> List[QueueItem]:
    """Reads pending items in FIFO order."""
    if not QUEUE_FILE.exists():
        return []

    items = []
    for line in QUEUE_FILE.read_text().splitlines():
        if not line.strip():
            continue
        try:
            item = QueueItem.from_json(line)
            if item.status == "pending":
                items.append(item)
        except Exception:
            continue
    return items  # Already in chronological order (append-only file)


def mark_done(item_id: str):
    """Marks item as done."""
    if not QUEUE_FILE.exists():
        return

    lines = []
    for line in QUEUE_FILE.read_text().splitlines():
        if not line.strip():
            continue
        try:
            item = QueueItem.from_json(line)
            if item.id == item_id:
                item.status = "done"
            lines.append(item.to_json())
        except Exception:
            lines.append(line)

    with open(QUEUE_FILE, 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write('\n'.join(lines) + '\n' if lines else '')
        fcntl.flock(f, fcntl.LOCK_UN)


def cleanup_done_items():
    """Removes completed items."""
    if not QUEUE_FILE.exists():
        return

    pending = []
    for line in QUEUE_FILE.read_text().splitlines():
        if not line.strip():
            continue
        try:
            item = QueueItem.from_json(line)
            if item.status == "pending":
                pending.append(item.to_json())
        except Exception:
            pass

    with open(QUEUE_FILE, 'w') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write('\n'.join(pending) + '\n' if pending else '')
        fcntl.flock(f, fcntl.LOCK_UN)
