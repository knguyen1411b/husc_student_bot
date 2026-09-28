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

        # Ưu tiên STUDENT_ID từ env/file, sau đó đến USERNAME từ file .env
        # Lưu ý: Trên Windows, os.getenv("USERNAME") là tên user máy tính (VD: knguyen1411b) nên cần tránh ghi đè
        student_id = (
            os.getenv("STUDENT_ID")
            or file_env.get("STUDENT_ID")
            or file_env.get("USERNAME")
            or (os.getenv("USERNAME") if os.name != "nt" else "")
            or ""
        )
        password = os.getenv("PASSWORD") or file_env.get("PASSWORD") or ""
        bot_token = os.getenv("TELEGRAM_BOT_TOKEN") or file_env.get("TELEGRAM_BOT_TOKEN") or ""
        chat_id = os.getenv("TELEGRAM_CHAT_ID") or file_env.get("TELEGRAM_CHAT_ID") or ""
        cron_secret = os.getenv("CRON_SECRET") or file_env.get("CRON_SECRET") or ""

        return {
            "STUDENT_ID": str(student_id).strip(),
            "PASSWORD": str(password),
            "TELEGRAM_BOT_TOKEN": str(bot_token).strip(),
            "TELEGRAM_CHAT_ID": str(chat_id).strip(),
            "CRON_SECRET": str(cron_secret).strip(),
        }
