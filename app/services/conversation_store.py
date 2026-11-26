# app/services/conversation_store.py

from app.services.services_imports import *
from asyncio import Lock
from datetime import datetime, timezone

# How long to keep inactive conversations
CONVERSATION_TTL_MINUTES = 30

class StoredConversation:
    def __init__(self):
        self.state = ConversationState()
        self.last_used = datetime.now(timezone.utc)

# In-memory store
_conversation_store: dict[str, StoredConversation] = {}

# Async lock to protect concurrent access
_store_lock = Lock()


async def get_conversation_state(session_id: str) -> ConversationState:
    """
    Returns a ConversationState scoped to a session_id.
    Thread-safe and auto-cleans expired sessions.
    """

    now = datetime.now(timezone.utc)

    async with _store_lock:

        # Cleanup expired sessions
        expired_keys = [
            key
            for key, value in _conversation_store.items()
            if now - value.last_used > timedelta(minutes=CONVERSATION_TTL_MINUTES)
        ]

        for key in expired_keys:
            del _conversation_store[key]

        # Create if missing
        if session_id not in _conversation_store:
            _conversation_store[session_id] = StoredConversation()

        # Update last used timestamp
        _conversation_store[session_id].last_used = now

        return _conversation_store[session_id].state