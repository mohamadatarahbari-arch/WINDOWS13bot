"""WINDOWS13 BOT — moderation starter.

The moderation functions below are platform-independent. A supported Rubika
client/API adapter must be connected before this can moderate a real group.

Keep credentials out of source control. Set RUBIKA_BOT_TOKEN as a private
environment variable in the hosting provider instead.
"""

import os
import re
import time
from collections import defaultdict, deque
from typing import Optional

BOT_TOKEN = os.getenv("RUBIKA_BOT_TOKEN")

# Add group-approved terms here; keep this list configurable.
BLOCKED_WORDS: set[str] = set()

LINK_PATTERN = re.compile(
    r"(https?://|www\.|t\.me/|rubika\.ir/)",
    re.IGNORECASE,
)

SPAM_WINDOW_SECONDS = 10
SPAM_MAX_MESSAGES = 5
_user_message_times: dict[str, deque[float]] = defaultdict(deque)


def contains_blocked_word(message: str) -> bool:
    text = (message or "").casefold()
    return any(word.casefold() in text for word in BLOCKED_WORDS)


def contains_link(message: str) -> bool:
    return bool(LINK_PATTERN.search(message or ""))


def is_spam(user_id: str, now: Optional[float] = None) -> bool:
    current_time = time.time() if now is None else now
    timestamps = _user_message_times[str(user_id)]
    timestamps.append(current_time)

    while timestamps and current_time - timestamps[0] > SPAM_WINDOW_SECONDS:
        timestamps.popleft()

    return len(timestamps) > SPAM_MAX_MESSAGES


def check_message(user_id: str, message: str) -> Optional[str]:
    """Return a moderation label, or None if no rule matched."""
    if contains_blocked_word(message):
        return "blocked_word"
    if contains_link(message):
        return "link_review"
    if is_spam(user_id):
        return "spam"
    return None


def main() -> None:
    if not BOT_TOKEN:
        print("RUBIKA_BOT_TOKEN is not configured.")
        print("Add it privately in your hosting provider's environment settings.")
        return

    print("WINDOWS13 BOT moderation core is ready.")
    print("A Rubika API adapter is still required for live group moderation.")


if __name__ == "__main__":
    main()
