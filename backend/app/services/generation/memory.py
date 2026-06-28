"""Redis 短期对话记忆 — 内存降级"""

from collections import defaultdict
from threading import Lock

_memory: dict[str, list[dict]] = defaultdict(list)
_lock = Lock()
MAX_TURNS = 10


class ConversationMemory:
    def append(self, conversation_id: str, role: str, content: str) -> None:
        with _lock:
            _memory[conversation_id].append({"role": role, "content": content})
            _memory[conversation_id] = _memory[conversation_id][-MAX_TURNS:]

    def get_history(self, conversation_id: str) -> list[dict]:
        with _lock:
            return list(_memory.get(conversation_id, []))

    def clear(self, conversation_id: str) -> None:
        with _lock:
            _memory.pop(conversation_id, None)


memory = ConversationMemory()
