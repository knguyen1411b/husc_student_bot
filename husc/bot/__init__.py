"""
Module Telegram Bot tích hợp cho HUSC Assistant
Bao gồm bàn phím, điều hướng, handlers xử lý lệnh và thông báo
"""

from .keyboards import build_main_menu_keyboard, build_back_keyboard
from .notifier import send_direct_message
from .handlers import (
    get_client,
    set_bot_commands,
    register_bot_handlers,
    periodic_check_task,
    start_command,
    today_command,
    week_command,
    exam_command,
    grades_command,
    messages_command,
    news_command,
    courses_command,
    conduct_command,
    id_command,
    text_router,
    handle_callback_query,
    AUTO_NOTIFICATION_USERS,
    LAST_NOTIFIED_MESSAGE_IDS,
)

__all__ = [
    "build_main_menu_keyboard",
    "build_back_keyboard",
    "send_direct_message",
    "get_client",
    "set_bot_commands",
    "register_bot_handlers",
    "periodic_check_task",
    "start_command",
    "today_command",
    "week_command",
    "exam_command",
    "grades_command",
    "messages_command",
    "news_command",
    "courses_command",
    "conduct_command",
    "id_command",
    "text_router",
    "handle_callback_query",
    "AUTO_NOTIFICATION_USERS",
    "LAST_NOTIFIED_MESSAGE_IDS",
]
