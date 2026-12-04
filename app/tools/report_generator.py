import csv
import json
import os
from datetime import date, datetime
from typing import Any

import pandas as pd

from app.config import settings


class ReportGenerator:
    def __init__(self, output_dir: str | None = None):
        self.output_dir = output_dir or settings.research_output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _json_serializer(self, obj: Any) -> Any:
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")

    def generate_json(self, run_id: str, data: dict[str, Any]) -> str:
        path = os.path.join(self.output_dir, f"{run_id}_report.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=self._json_serializer, ensure_ascii=False)
        return path

    def generate_csv(self, run_id: str, competitors: list[dict[str, Any]]) -> str:
        path = os.path.join(self.output_dir, f"{run_id}_competitors.csv")
        if not competitors:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write("")
            return path
        fieldnames = sorted({k for c in competitors for k in c.keys()})
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for row in competitors:
                writer.writerow(row)
        return path

    def generate_excel(self, run_id: str, competitors: list[dict[str, Any]]) -> str | None:
        try:
            path = os.path.join(self.output_dir, f"{run_id}_competitors.xlsx")
            df = pd.DataFrame(competitors)
            df.to_excel(path, index=False)
            return path
        except Exception:
            return None

    def list_reports(self, run_id: str) -> list[dict[str, str]]:
        reports = []
        if not os.path.isdir(self.output_dir):
            return reports
        for fname in os.listdir(self.output_dir):
            if fname.startswith(f"{run_id}_"):
                fmt = fname.rsplit(".", 1)[-1].upper() if "." in fname else "FILE"
                reports.append({"name": fname, "path": os.path.join(self.output_dir, fname), "format": fmt})
        return reports
