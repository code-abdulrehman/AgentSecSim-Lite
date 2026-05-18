import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict


def log_run(log_path: str | Path, payload: Dict[str, Any]) -> None:
    ts = datetime.now(timezone.utc).isoformat()
    record = {"timestamp": ts, **payload}

    p = Path(log_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def append_summary_csv(csv_path: str | Path, row: Dict[str, Any]) -> None:
    p = Path(csv_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    exists = p.exists() and p.stat().st_size > 0

    with open(p, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(row.keys()))
        if not exists:
            writer.writeheader()
        writer.writerow(row)
