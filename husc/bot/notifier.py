"""
Module gửi tin nhắn trực tiếp qua HTTP Telegram Bot API & xử lý thông báo tự động
"""

import requests
from typing import Dict, Any


def send_direct_message(bot_token: str, chat_id: str, html_text: str) -> Dict[str, Any]:
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": html_text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True
    }
    res = requests.post(url, json=payload, timeout=15)
    return res.json()
