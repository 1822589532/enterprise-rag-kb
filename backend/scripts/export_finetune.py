#!/usr/bin/env python3
"""导出 Bad Case JSONL 供微调"""

import json
from pathlib import Path


def main():
    base = Path("data/bad_cases")
    out = Path("data/finetune_export.jsonl")
    out.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with out.open("w", encoding="utf-8") as fout:
        for p in sorted(base.glob("*.jsonl")):
            for line in p.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                rec = json.loads(line)
                fout.write(json.dumps({"messages": [
                    {"role": "user", "content": rec.get("question", "")},
                    {"role": "assistant", "content": rec.get("answer", "")},
                ]}, ensure_ascii=False) + "\n")
                count += 1
    print(f"Exported {count} records to {out}")


if __name__ == "__main__":
    main()
