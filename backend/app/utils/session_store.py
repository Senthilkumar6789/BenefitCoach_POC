"""
Session store abstraction.
Supports in-memory (default for POC) and Redis backends.
Chat history is stored per session_id.
"""
import json
import uuid
import logging
from abc import ABC, abstractmethod
from datetime import datetime

from app.config import settings

logger = logging.getLogger(__name__)


class BaseSessionStore(ABC):
    @abstractmethod
    def get_history(self, session_id: str) -> list[dict]:
        ...

    @abstractmethod
    def append_turn(self, session_id: str, role: str, content: str) -> None:
        ...

    @abstractmethod
    def create_session(self, user_id: str) -> str:
        ...


class InMemorySessionStore(BaseSessionStore):
    def __init__(self):
        self._sessions: dict[str, list[dict]] = {}

    def create_session(self, user_id: str) -> str:
        session_id = f"{user_id}-{uuid.uuid4().hex[:8]}"
        self._sessions[session_id] = []
        return session_id

    def get_history(self, session_id: str) -> list[dict]:
        return self._sessions.get(session_id, [])

    def append_turn(self, session_id: str, role: str, content: str) -> None:
        if session_id not in self._sessions:
            self._sessions[session_id] = []
        self._sessions[session_id].append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        })


class RedisSessionStore(BaseSessionStore):
    def __init__(self):
        import redis
        self._r = redis.from_url(settings.redis_url, decode_responses=True)
        self._ttl = 3600  # 1 hour

    def _key(self, session_id: str) -> str:
        return f"benefit_coach:session:{session_id}"

    def create_session(self, user_id: str) -> str:
        session_id = f"{user_id}-{uuid.uuid4().hex[:8]}"
        self._r.set(self._key(session_id), json.dumps([]), ex=self._ttl)
        return session_id

    def get_history(self, session_id: str) -> list[dict]:
        raw = self._r.get(self._key(session_id))
        return json.loads(raw) if raw else []

    def append_turn(self, session_id: str, role: str, content: str) -> None:
        history = self.get_history(session_id)
        history.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
        })
        self._r.set(self._key(session_id), json.dumps(history), ex=self._ttl)


def get_session_store() -> BaseSessionStore:
    if settings.session_backend == "redis":
        try:
            store = RedisSessionStore()
            logger.info("Using Redis session store")
            return store
        except Exception as e:
            logger.warning("Redis unavailable (%s), falling back to in-memory", e)
    logger.info("Using in-memory session store")
    return InMemorySessionStore()


# Singleton
_store: BaseSessionStore | None = None


def session_store() -> BaseSessionStore:
    global _store
    if _store is None:
        _store = get_session_store()
    return _store
