"""
HUSC Super Assistant Telegram Bot (Polling & CLI Mode)
Trợ lý sinh viên HUSC: Thời khóa biểu, Lịch thi, Bảng điểm, Tin nhắn & Thông báo tự động
"""

import sys
import argparse
from telegram.ext import Application

from husc.config import Config
from husc.client import HUSCClient
from husc.bot import (
    register_bot_handlers,
    set_bot_commands,
    periodic_check_task,
    send_direct_message,
)
from husc.formatters import (
    format_today_telegram,
    format_weekly_telegram,
    format_exam_schedule_telegram,
    format_study_results_telegram,
    format_conduct_telegram,
    format_messages_telegram,
    format_news_telegram,
    format_courses_telegram,
)

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def get_client() -> HUSCClient:
    """Khởi tạo và đăng nhập HUSCClient từ cấu hình."""
    cfg = Config.get()
    student_id = cfg.get("STUDENT_ID")
    password = cfg.get("PASSWORD")

    if not student_id or not password:
        raise ValueError("Vui lòng cấu hình STUDENT_ID và PASSWORD trong file .env!")

    client = HUSCClient()
    client.login(student_id=student_id, password=password)
    return client


def run_direct_send(mode: str = "today") -> bool:
    """Kết nối HUSC và gửi ngay nội dung tương ứng đến Telegram Chat ID."""
    cfg = Config.get()
    bot_token = cfg.get("TELEGRAM_BOT_TOKEN")
    chat_id = cfg.get("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        print("❌ Lỗi: Cần cấu hình TELEGRAM_BOT_TOKEN và TELEGRAM_CHAT_ID trong .env để gửi trực tiếp!")
        return False

    print(f"Connecting to HUSC and fetching {mode}...")
    client = get_client()
    student_name = client.student_info.get("name", "Sinh viên")
    student_id = client.student_info.get("student_id", "")

    if mode == "today":
        data = client.get_weekly_schedule()
        text = format_today_telegram(data, student_name, student_id)
    elif mode == "week":
        data = client.get_weekly_schedule()
        text = format_weekly_telegram(data, student_name, student_id)
    elif mode == "exam":
        data = client.get_exam_schedule()
        text = format_exam_schedule_telegram(data, student_name, student_id)
    elif mode == "grades":
        data = client.get_study_results()
        text = format_study_results_telegram(data, student_name, student_id)
    elif mode == "conduct":
        data = client.get_conduct_results()
        text = format_conduct_telegram(data, student_name, student_id)
    elif mode == "messages":
        data = client.get_messages(page=1)
        text = format_messages_telegram(data, student_name, student_id)
    elif mode == "news":
        data = client.get_news(limit=8)
        text = format_news_telegram(data)
    elif mode == "courses":
        data = client.get_registered_courses()
        text = format_courses_telegram(data, student_name, student_id)
    else:
        text = "Yêu cầu không hợp lệ."

    print(f"Sending message to Telegram Chat ID {chat_id}...")
    res = send_direct_message(bot_token, chat_id, text)
    if not res.get("ok"):
        print(f"❌ Gửi Telegram thất bại: {res.get('description')}")
        return False

    print("✔ Gửi thông báo đến Telegram thành công!")
    return True


def run_bot():
    """Khởi chạy Telegram Bot ở chế độ Polling (VPS / Máy tính cá nhân)."""
    cfg = Config.get()
    token = cfg.get("TELEGRAM_BOT_TOKEN")

    if not token or token == "your_telegram_bot_token_here":
        print("\n" + "=" * 60)
        print("❌ Chưa cấu hình TELEGRAM_BOT_TOKEN trong file .env!")
        print("=" * 60)
        return

    print("🚀 Đang khởi động HUSC Super Assistant Telegram Bot...")
    app = Application.builder().token(token).post_init(set_bot_commands).build()

    # Đăng ký các handler từ husc.bot
    register_bot_handlers(app)

    # Lên lịch kiểm tra tin nhắn ngầm định kỳ nếu có JobQueue
    if app.job_queue:
        app.job_queue.run_repeating(periodic_check_task, interval=900, first=30)

    print("✔ Bot đã sẵn sàng nhận lệnh với toàn bộ tính năng cao cấp! Nhấn Ctrl+C để dừng.")
    app.run_polling()


def main():
    parser = argparse.ArgumentParser(description="HUSC Schedule & Notifications Telegram Bot")
    parser.add_argument("--send-today", action="store_true", help="Gửi ngay lịch học hôm nay")
    parser.add_argument("--send-week", action="store_true", help="Gửi ngay thời khóa biểu tuần")
    parser.add_argument("--send-exam", action="store_true", help="Gửi ngay lịch thi")
    parser.add_argument("--send-grades", action="store_true", help="Gửi ngay bảng điểm")
    parser.add_argument("--send-conduct", action="store_true", help="Gửi ngay điểm rèn luyện")
    parser.add_argument("--send-messages", action="store_true", help="Gửi ngay danh sách tin nhắn đến")
    parser.add_argument("--send-news", action="store_true", help="Gửi ngay thông báo mới từ trường")
    parser.add_argument("--send-courses", action="store_true", help="Gửi ngay danh sách học phần")

    args = parser.parse_args()

    if args.send_today:
        run_direct_send("today")
    elif args.send_week:
        run_direct_send("week")
    elif args.send_exam:
        run_direct_send("exam")
    elif args.send_grades:
        run_direct_send("grades")
    elif args.send_conduct:
        run_direct_send("conduct")
    elif args.send_messages:
        run_direct_send("messages")
    elif args.send_news:
        run_direct_send("news")
    elif args.send_courses:
        run_direct_send("courses")
    else:
        run_bot()


if __name__ == "__main__":
    main()
