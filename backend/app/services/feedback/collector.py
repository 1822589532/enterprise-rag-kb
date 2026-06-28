"""Bad Case 收集与 JSONL 导出"""

import json
from datetime import UTC, datetime
from pathlib import Path


class FeedbackCollector:
    def __init__(self, base_dir: str = "data/bad_cases"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)

    def record(
        self,
        tenant_id: str,
        rating: int,
        question: str | None,
        answer: str | None,
        comment: str | None = None,
    ) -> None:
        if rating >= 0:
            return
        date_str = datetime.now(UTC).strftime("%Y-%m-%d")
        path = self.base_dir / f"{date_str}.jsonl"
        record = {
            "tenant_id": tenant_id,
            "question": question,
            "answer": answer,
            "comment": comment,
            "timestamp": datetime.now(UTC).isoformat(),
        }
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    def count_bad_cases(self) -> int:
        total = 0
        if not self.base_dir.exists():
            return 0
        for p in self.base_dir.glob("*.jsonl"):
            total += sum(1 for _ in p.open(encoding="utf-8"))
        return total
