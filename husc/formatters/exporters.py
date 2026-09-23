"""
Xuất dữ liệu thời khóa biểu ra các định dạng file (JSON, CSV, iCalendar)
"""

import json
import csv
import datetime
from typing import List, Dict, Any


def export_json(data: Any, filepath: str = "thoi_khoa_bieu.json", student_info: Dict[str, str] = None) -> None:
    if student_info is None:
        student_info = {}
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump({
            "student_id": student_info.get("student_id", ""),
            "student_name": student_info.get("name", ""),
            "updated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "data": data
        }, f, ensure_ascii=False, indent=2)


def export_csv(schedule_data: List[Dict[str, Any]], filepath: str = "thoi_khoa_bieu.csv") -> None:
    if not schedule_data:
        return
    keys = list(schedule_data[0].keys())
    with open(filepath, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        writer.writeheader()
        for row in schedule_data:
            writer.writerow(row)
