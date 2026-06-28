"""轻量知识图谱适配 — MVP 实体索引"""

import re
from dataclasses import dataclass, field


@dataclass
class Entity:
    name: str
    entity_type: str = "concept"


@dataclass
class GraphStore:
    entities: dict[str, list[Entity]] = field(default_factory=dict)

    def extract_and_store(self, tenant_id: str, text: str) -> list[Entity]:
        found: list[Entity] = []
        for match in re.findall(r"[\u4e00-\u9fff]{2,6}", text):
            if len(match) >= 2:
                ent = Entity(name=match)
                found.append(ent)
        self.entities.setdefault(tenant_id, []).extend(found[:50])
        return found

    def expand_query(self, tenant_id: str, query: str) -> str:
        ents = self.entities.get(tenant_id, [])
        related = [e.name for e in ents if e.name in query][:3]
        if related:
            return f"{query} {' '.join(related)}"
        return query


_graph_store = GraphStore()


def get_graph_store() -> GraphStore:
    return _graph_store
