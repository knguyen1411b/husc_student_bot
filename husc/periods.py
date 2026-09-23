"""
Quản lý cấu hình & quy đổi khung giờ học chính xác theo Tiết học HUSC
Đọc dữ liệu từ file periods.json nếu có, hoặc sử dụng cấu hình mặc định của HUSC
"""

import os
import re
import json
from pathlib import Path
from typing import Dict, Any, Optional, Tuple

# Cấu hình mặc định theo quy định khung giờ học chuẩn của Đại học Khoa học Huế
DEFAULT_PERIOD_SCHEDULE: Dict[str, Dict[str, str]] = {
    "1": {"start": "07:00", "end": "07:50", "session": "Sáng"},
    "2": {"start": "07:55", "end": "08:45", "session": "Sáng"},
    "3": {"start": "08:50", "end": "09:40", "session": "Sáng"},
    "4": {"start": "09:50", "end": "10:40", "session": "Sáng"},
    "5": {"start": "10:45", "end": "11:35", "session": "Sáng"},
    "6": {"start": "13:00", "end": "13:50", "session": "Chiều"},
    "7": {"start": "13:55", "end": "14:45", "session": "Chiều"},
    "8": {"start": "14:50", "end": "15:40", "session": "Chiều"},
    "9": {"start": "15:50", "end": "16:40", "session": "Chiều"},
    "10": {"start": "16:45", "end": "17:35", "session": "Chiều"},
    "11": {"start": "18:00", "end": "18:50", "session": "Tối"},
    "12": {"start": "18:55", "end": "19:45", "session": "Tối"},
    "13": {"start": "19:50", "end": "20:40", "session": "Tối"},
}


def load_period_config() -> Dict[str, Dict[str, str]]:
    """Đọc cấu hình tiết học từ file periods.json (ở thư mục gốc hoặc thư mục package)."""
    search_paths = [
        Path("periods.json"),
        Path(__file__).parent.parent / "periods.json",
        Path(__file__).parent / "periods.json",
    ]

    for path in search_paths:
        if path.exists():
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict) and data:
                        return data
            except Exception:
                pass

    return DEFAULT_PERIOD_SCHEDULE


def extract_period_numbers(periods_str: str) -> Tuple[Optional[int], Optional[int]]:
    """
    Trích xuất tiết bắt đầu và tiết kết thúc từ chuỗi mô tả tiết học.
    Ví dụ: '2 - 4' -> (2, 4), '11-13' -> (11, 13), '6' -> (6, 6)
    """
    if not periods_str:
        return None, None

    numbers = [int(n) for n in re.findall(r"\d+", str(periods_str))]
    if not numbers:
        return None, None

    return numbers[0], numbers[-1]


def get_period_time_range(periods_str: str) -> Optional[str]:
    """
    Trả về khung giờ học chính xác từ chuỗi tiết học.
    Ví dụ: '2 - 4' -> '07:55 - 10:40'
           '11 - 13' -> '18:00 - 20:40'
           '6 - 8' -> '13:00 - 15:40'
    """
    start_p, end_p = extract_period_numbers(periods_str)
    if start_p is None or end_p is None:
        return None

    schedule = load_period_config()
    start_info = schedule.get(str(start_p))
    end_info = schedule.get(str(end_p))

    if start_info and end_info:
        return f"{start_info['start']} - {end_info['end']}"
    elif start_info:
        return f"{start_info['start']} - {start_info['end']}"

    return None


def format_period_display(periods_str: str) -> str:
    """
    Định dạng hiển thị kết hợp giữa Khung giờ học chính xác và số Tiết.
    Ví dụ: '2 - 4' -> '07:55 - 10:40 (Tiết 2 - 4)'
           '11 - 13' -> '18:00 - 20:40 (Tiết 11 - 13)'
    """
    if not periods_str:
        return "Chưa rõ"

    time_range = get_period_time_range(periods_str)
    cleaned_periods = periods_str.replace("Tiết", "").strip()

    if time_range:
        return f"{time_range} (Tiết {cleaned_periods})"
    return f"Tiết {cleaned_periods}"
