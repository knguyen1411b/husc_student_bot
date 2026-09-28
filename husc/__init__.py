"""
HUSC Python Package - Bộ công cụ và thư viện tích hợp cổng sinh viên HUSC
Hỗ trợ đăng nhập, trích xuất dữ liệu, định dạng hiển thị và Telegram Bot
"""

from .config import Config
from .client import HUSCClient
from .parsers import (
    parse_weekly_schedule,
    parse_registered_courses,
    parse_exam_schedule,
    parse_study_results,
    parse_conduct_results,
    parse_inbox_messages,
    parse_school_news,
)
from .formatters import (
    VN_TZ,
    get_vietnam_now,
    get_vietnam_today,
    format_weekly_telegram,
    format_today_telegram,
    format_exam_schedule_telegram,
    format_study_results_telegram,
    format_conduct_telegram,
    format_courses_telegram,
    format_messages_telegram,
    format_news_telegram,
    get_welcome_card,
    export_json,
    export_csv,
)

from .periods import (
    load_period_config,
    get_period_time_range,
    format_period_display,
)

__version__ = "2.0.0"
__all__ = [
    "Config",
    "HUSCClient",
    "VN_TZ",
    "get_vietnam_now",
    "get_vietnam_today",
    "load_period_config",
    "get_period_time_range",
    "format_period_display",
    "parse_weekly_schedule",
    "parse_registered_courses",
    "parse_exam_schedule",
    "parse_study_results",
    "parse_conduct_results",
    "parse_inbox_messages",
    "parse_school_news",
    "format_weekly_telegram",
    "format_today_telegram",
    "format_exam_schedule_telegram",
    "format_study_results_telegram",
    "format_conduct_telegram",
    "format_courses_telegram",
    "format_messages_telegram",
    "format_news_telegram",
    "get_welcome_card",
    "export_json",
    "export_csv",
]

