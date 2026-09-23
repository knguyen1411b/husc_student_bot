"""
HUSC Telegram Assistant - Vercel Serverless Function (FastAPI)
Hỗ trợ Telegram Webhook và API Cron Trigger từ các công cụ bên ngoài (cron-job.org, Vercel Cron, GitHub Actions)
"""

import sys
import datetime
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request, Query, Header, HTTPException
from fastapi.responses import JSONResponse
import requests
from telegram import Update
from telegram.ext import Application

# Đảm bảo package husc có thể import từ thư mục gốc
sys.path.insert(0, str(Path(__file__).parent.parent))
from husc.config import Config
from husc.client import HUSCClient
from husc.bot import (
    register_bot_handlers,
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

app = FastAPI(
    title="HUSC Telegram Bot Serverless API",
    description="Vercel Serverless Webhook & Cron Endpoint for HUSC Student Assistant",
    version="2.0.0"
)

# ================= VERCEL PATH REWRITE MIDDLEWARE =================

@app.middleware("http")
async def fix_vercel_path_middleware(request: Request, call_next):
    """Chuẩn hóa path khi Vercel rewrite đường dẫn sang /api/index.py."""
    raw_path = request.scope.get("path", "")
    for prefix in ["/api/index.py", "/api/index"]:
        if raw_path.startswith(prefix):
            new_path = raw_path[len(prefix):]
            if not new_path.startswith("/"):
                new_path = "/" + new_path
            request.scope["path"] = new_path
            break
    response = await call_next(request)
    return response


# ================= TELEGRAM APP INSTANCE CHO SERVERLESS =================

_telegram_app: Optional[Application] = None


def get_telegram_app() -> Optional[Application]:
    """Khởi tạo và đăng ký các handlers cho Telegram Application trong môi trường Serverless."""
    global _telegram_app
    if _telegram_app is not None:
        return _telegram_app

    cfg = Config.get()
    token = cfg.get("TELEGRAM_BOT_TOKEN")
    if not token:
        return None

    _telegram_app = Application.builder().token(token).build()
    register_bot_handlers(_telegram_app)
    return _telegram_app


def get_authenticated_client() -> HUSCClient:
    """Khởi tạo client HUSC và đăng nhập."""
    cfg = Config.get()
    student_id = cfg.get("STUDENT_ID")
    password = cfg.get("PASSWORD")

    if not student_id or not password:
        raise ValueError("Vui lòng cấu hình USERNAME/STUDENT_ID và PASSWORD trong Environment Variables!")

    client = HUSCClient()
    client.login(student_id=student_id, password=password)
    return client


# ================= FASTAPI ENDPOINTS =================

@app.get("/")
@app.get("/api")
@app.get("/api/index.py")
def index():
    """Trang chủ kiểm tra trạng thái hoạt động của Serverless Function."""
    return {
        "status": "online",
        "service": "HUSC Student Portal Assistant (Vercel Serverless)",
        "timestamp": datetime.datetime.now().isoformat(),
        "endpoints": {
            "cron_trigger": "/api/cron (Dành cho cron-job.org / Vercel Cron gọi định kỳ)",
            "telegram_webhook": "/api/webhook (Dành cho Telegram Webhook)",
            "set_webhook": "/api/set-webhook?url=https://your-domain.vercel.app"
        }
    }


@app.api_route("/api/cron", methods=["GET", "POST"])
@app.api_route("/cron", methods=["GET", "POST"])
def daily_cron_trigger(
    secret: Optional[str] = Query(None),
    mode: str = Query("today", description="Chế độ kiểm tra: today, week, exam, grades, conduct, messages, news, courses, full"),
    authorization: Optional[str] = Header(None)
):
    """
    Endpoint kích hoạt kiểm tra và gửi lịch học / tin nhắn về Telegram.
    Được gọi tự động hàng ngày từ cron-job.org, EasyCron, GitHub Actions hoặc Vercel Cron.
    """
    cfg = Config.get()
    expected_secret = cfg.get("CRON_SECRET")

    # Kiểm tra bảo mật với CRON_SECRET nếu có
    if expected_secret:
        auth_token = authorization.replace("Bearer ", "") if authorization else ""
        if secret != expected_secret and auth_token != expected_secret:
            raise HTTPException(status_code=401, detail="Invalid CRON_SECRET token!")

    bot_token = cfg.get("TELEGRAM_BOT_TOKEN")
    chat_id = cfg.get("TELEGRAM_CHAT_ID")

    if not bot_token or not chat_id:
        raise HTTPException(
            status_code=400,
            detail="Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in Environment Variables!"
        )

    try:
        client = get_authenticated_client()
        student_name = client.student_info.get("name", "Sinh viên")
        student_id = client.student_info.get("student_id", "")
        sent_messages = []

        if mode in ["today", "full"]:
            weekly_items = client.get_weekly_schedule()
            today_text = format_today_telegram(weekly_items, student_name, student_id)
            res = send_direct_message(bot_token, chat_id, today_text)
            sent_messages.append({"type": "today_schedule", "result": res})

        if mode in ["messages", "full"]:
            messages = client.get_messages(page=1)
            unread_count = sum(1 for m in messages if m.get("is_unread"))
            if unread_count > 0 or mode == "messages":
                msg_text = format_messages_telegram(messages, student_name, student_id)
                res = send_direct_message(bot_token, chat_id, msg_text)
                sent_messages.append({"type": "messages", "result": res, "unread": unread_count})

        if mode == "week":
            weekly_items = client.get_weekly_schedule()
            week_text = format_weekly_telegram(weekly_items, student_name, student_id)
            res = send_direct_message(bot_token, chat_id, week_text)
            sent_messages.append({"type": "week_schedule", "result": res})

        if mode == "exam":
            exams = client.get_exam_schedule()
            exam_text = format_exam_schedule_telegram(exams, student_name, student_id)
            res = send_direct_message(bot_token, chat_id, exam_text)
            sent_messages.append({"type": "exam_schedule", "result": res})

        if mode == "grades":
            grades = client.get_study_results()
            grades_text = format_study_results_telegram(grades, student_name, student_id)
            res = send_direct_message(bot_token, chat_id, grades_text)
            sent_messages.append({"type": "study_results", "result": res})

        if mode == "conduct":
            conducts = client.get_conduct_results()
            conduct_text = format_conduct_telegram(conducts, student_name, student_id)
            res = send_direct_message(bot_token, chat_id, conduct_text)
            sent_messages.append({"type": "conduct_results", "result": res})

        if mode == "courses":
            courses = client.get_registered_courses()
            courses_text = format_courses_telegram(courses, student_name, student_id)
            res = send_direct_message(bot_token, chat_id, courses_text)
            sent_messages.append({"type": "courses", "result": res})

        if mode == "news":
            news = client.get_news(limit=6)
            news_text = format_news_telegram(news)
            res = send_direct_message(bot_token, chat_id, news_text)
            sent_messages.append({"type": "news", "result": res})

        return {
            "status": "success",
            "message": "Cron check executed and notifications sent to Telegram!",
            "mode": mode,
            "chat_id": chat_id,
            "timestamp": datetime.datetime.now().isoformat(),
            "details": sent_messages
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi khi thực hiện kiểm tra HUSC: {str(e)}")


@app.post("/api/webhook")
@app.post("/webhook")
async def telegram_webhook(request: Request):
    """Xử lý webhook từ Telegram khi người dùng bấm nút hoặc nhắn tin."""
    bot = get_telegram_app()
    if not bot:
        return JSONResponse({"status": "error", "message": "Bot token not configured"}, status_code=500)

    try:
        data = await request.json()
        update = Update.de_json(data, bot.bot)

        # Xử lý update bất đồng bộ
        await bot.initialize()
        await bot.process_update(update)
        return {"status": "ok"}
    except Exception as e:
        return JSONResponse({"status": "error", "detail": str(e)}, status_code=500)


@app.get("/api/set-webhook")
@app.get("/set-webhook")
def set_webhook_url(url: str = Query(..., description="Vercel App Domain, ví dụ: https://my-bot.vercel.app")):
    """Tiện ích tự động cài đặt Webhook URL cho Telegram."""
    cfg = Config.get()
    bot_token = cfg.get("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        raise HTTPException(status_code=400, detail="Missing TELEGRAM_BOT_TOKEN!")

    webhook_endpoint = f"{url.rstrip('/')}/api/webhook"
    tg_url = f"https://api.telegram.org/bot{bot_token}/setWebhook?url={webhook_endpoint}"
    res = requests.get(tg_url, timeout=10)
    return res.json()
