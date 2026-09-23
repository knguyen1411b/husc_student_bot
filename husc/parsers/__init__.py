from .schedule import parse_weekly_schedule
from .courses import parse_registered_courses
from .exam import parse_exam_schedule
from .grades import parse_study_results, parse_conduct_results
from .messages import parse_inbox_messages, parse_school_news

__all__ = [
    "parse_weekly_schedule",
    "parse_registered_courses",
    "parse_exam_schedule",
    "parse_study_results",
    "parse_conduct_results",
    "parse_inbox_messages",
    "parse_school_news",
]
