"""
Quản lý cấu hình & biến môi trường tập trung cho HUSC Assistant
"""

import os
from pathlib import Path
from dotenv import dotenv_values, load_dotenv

# Tự động nạp .env nếu có
load_dotenv(override=True)


class Config:
    @staticmethod
    def get():
        """Lấy toàn bộ biến môi trường từ hệ thống (Vercel) hoặc file .env cục bộ."""
        env_path = Path(__file__).parent.parent / ".env"
        file_env = dotenv_values(env_path) if env_path.exists() else {}

        student_id = (
            os.getenv("USERNAME")
            or os.getenv("STUDENT_ID")
            or file_env.get("STUDENT_ID")
            or file_env.get("USERNAME")
            or ""
        )
        password = os.getenv("PASSWORD") or file_env.get("PASSWORD") or ""
        bot_token = os.getenv("TELEGRAM_BOT_TOKEN") or file_env.get("TELEGRAM_BOT_TOKEN") or ""
        chat_id = os.getenv("TELEGRAM_CHAT_ID") or file_env.get("TELEGRAM_CHAT_ID") or ""
        cron_secret = os.getenv("CRON_SECRET") or file_env.get("CRON_SECRET") or ""

        return {
            "STUDENT_ID": student_id.strip(),
            "PASSWORD": password,
            "TELEGRAM_BOT_TOKEN": bot_token.strip(),
            "TELEGRAM_CHAT_ID": chat_id.strip(),
            "CRON_SECRET": cron_secret.strip(),
        }
