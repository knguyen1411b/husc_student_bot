"""
Xây dựng bàn phím Inline nút bấm hiện đại cho Telegram Bot
"""

from telegram import InlineKeyboardMarkup, InlineKeyboardButton


def build_main_menu_keyboard(is_auto_on: bool = False) -> InlineKeyboardMarkup:
    bell_text = "🔔 Nhắc lịch: BẬT" if is_auto_on else "🔕 Nhắc lịch: TẮT"

    keyboard = [
        [
            InlineKeyboardButton("📅 LỊCH HÔM NAY", callback_data="menu_today"),
            InlineKeyboardButton("🗓 LỊCH TUẦN NÀY", callback_data="menu_week"),
        ],
        [
            InlineKeyboardButton("🎯 LỊCH THI HỌC KỲ", callback_data="menu_exam"),
            InlineKeyboardButton("📊 BẢNG ĐIỂM & GPA", callback_data="menu_grades"),
        ],
        [
            InlineKeyboardButton("📬 HỘP THƯ TIN NHẮN", callback_data="menu_messages"),
            InlineKeyboardButton("📢 THÔNG BÁO MỚI", callback_data="menu_news"),
        ],
        [
            InlineKeyboardButton("📚 HỌC PHẦN ĐÃ ĐK", callback_data="menu_courses"),
            InlineKeyboardButton("🎖️ ĐIỂM RÈN LUYỆN", callback_data="menu_conduct"),
        ],
        [
            InlineKeyboardButton(bell_text, callback_data="toggle_auto"),
            InlineKeyboardButton("🆔 THÔNG TIN SV", callback_data="menu_id"),
        ],
        [
            InlineKeyboardButton("🌐 MỞ STUDENT.HUSC.EDU.VN", url="https://student.husc.edu.vn"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


def build_back_keyboard(current_action: str = "menu_today") -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton("🔄 Làm mới", callback_data=current_action),
            InlineKeyboardButton("🔙 Menu chính", callback_data="menu_main"),
        ]
    ]
    return InlineKeyboardMarkup(keyboard)
