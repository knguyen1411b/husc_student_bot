"""
Bộ xử lý sự kiện (Commands & Callbacks) cho Telegram Bot
"""

from telegram import Update, BotCommand
from telegram.ext import (
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from ..config import Config
from ..client import HUSCClient
from ..formatters import (
    get_welcome_card,
    format_weekly_telegram,
    format_today_telegram,
    format_exam_schedule_telegram,
    format_study_results_telegram,
    format_conduct_telegram,
    format_courses_telegram,
    format_messages_telegram,
    format_news_telegram,
)
from .keyboards import build_main_menu_keyboard, build_back_keyboard

AUTO_NOTIFICATION_USERS = set()
LAST_NOTIFIED_MESSAGE_IDS = set()

# Tự động nạp chat_id từ config nếu có
_initial_cfg = Config.get()
_initial_chat_id = _initial_cfg.get("TELEGRAM_CHAT_ID")
if _initial_chat_id:
    try:
        AUTO_NOTIFICATION_USERS.add(int(_initial_chat_id))
    except (ValueError, TypeError):
        pass



def get_client() -> HUSCClient:
    cfg = Config.get()
    student_id = cfg.get("STUDENT_ID")
    password = cfg.get("PASSWORD")
    if not student_id or not password:
        raise ValueError("Vui lòng cấu hình USERNAME/STUDENT_ID và PASSWORD trong file .env!")
    client = HUSCClient()
    client.login(student_id=student_id, password=password)
    return client


async def set_bot_commands(application):
    commands = [
        BotCommand("start", "🏠 Menu chính"),
        BotCommand("today", "📅 Lịch học hôm nay"),
        BotCommand("week", "🗓 Thời khóa biểu tuần"),
        BotCommand("exam", "🎯 Lịch thi học kỳ"),
        BotCommand("grades", "📊 Bảng điểm & Kết quả học tập"),
        BotCommand("messages", "📬 Hộp thư tin nhắn"),
        BotCommand("news", "📢 Thông báo nhà trường"),
        BotCommand("courses", "📚 Danh sách học phần"),
        BotCommand("conduct", "🎖️ Điểm rèn luyện"),
        BotCommand("id", "🆔 Xem Chat ID của bạn"),
    ]
    await application.bot.set_my_commands(commands)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id
    cfg = Config.get()
    student_id = cfg.get("STUDENT_ID", "")
    is_auto = chat_id in AUTO_NOTIFICATION_USERS

    text = get_welcome_card(user.first_name, student_id=student_id)
    await update.message.reply_html(text, reply_markup=build_main_menu_keyboard(is_auto))


async def today_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_html("⏳ <i>Đang kết nối HUSC và lấy lịch học hôm nay...</i>")
    try:
        client = get_client()
        weekly = client.get_weekly_schedule()
        text = format_today_telegram(weekly, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
        await msg.edit_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_today"))
    except Exception as e:
        await msg.edit_text(f"❌ <b>Lỗi:</b>\n<code>{e}</code>", parse_mode="HTML", reply_markup=build_back_keyboard("menu_main"))


async def week_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_html("⏳ <i>Đang tải thời khóa biểu tuần từ HUSC...</i>")
    try:
        client = get_client()
        weekly = client.get_weekly_schedule()
        text = format_weekly_telegram(weekly, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
        await msg.edit_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_week"))
    except Exception as e:
        await msg.edit_text(f"❌ <b>Lỗi:</b>\n<code>{e}</code>", parse_mode="HTML", reply_markup=build_back_keyboard("menu_main"))


async def exam_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_html("⏳ <i>Đang tra cứu lịch thi kết thúc học phần...</i>")
    try:
        client = get_client()
        exams = client.get_exam_schedule()
        text = format_exam_schedule_telegram(exams, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
        await msg.edit_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_exam"))
    except Exception as e:
        await msg.edit_text(f"❌ <b>Lỗi:</b>\n<code>{e}</code>", parse_mode="HTML", reply_markup=build_back_keyboard("menu_main"))


async def grades_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_html("⏳ <i>Đang tải bảng điểm và kết quả học tập...</i>")
    try:
        client = get_client()
        semesters = client.get_study_results()
        text = format_study_results_telegram(semesters, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
        await msg.edit_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_grades"))
    except Exception as e:
        await msg.edit_text(f"❌ <b>Lỗi:</b>\n<code>{e}</code>", parse_mode="HTML", reply_markup=build_back_keyboard("menu_main"))


async def messages_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_html("⏳ <i>Đang kiểm tra hộp thư tin nhắn đến...</i>")
    try:
        client = get_client()
        messages = client.get_messages(page=1)
        text = format_messages_telegram(messages, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
        await msg.edit_text(
            text,
            parse_mode="HTML",
            disable_web_page_preview=True,
            reply_markup=build_back_keyboard("menu_messages")
        )
    except Exception as e:
        await msg.edit_text(f"❌ <b>Lỗi:</b>\n<code>{e}</code>", parse_mode="HTML", reply_markup=build_back_keyboard("menu_main"))


async def news_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_html("⏳ <i>Đang tải thông báo từ trường...</i>")
    try:
        client = get_client()
        news = client.get_news(limit=8)
        text = format_news_telegram(news)
        await msg.edit_text(
            text,
            parse_mode="HTML",
            disable_web_page_preview=True,
            reply_markup=build_back_keyboard("menu_news")
        )
    except Exception as e:
        await msg.edit_text(f"❌ <b>Lỗi:</b>\n<code>{e}</code>", parse_mode="HTML", reply_markup=build_back_keyboard("menu_main"))


async def courses_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_html("⏳ <i>Đang tải danh sách học phần học kỳ...</i>")
    try:
        client = get_client()
        courses = client.get_registered_courses()
        text = format_courses_telegram(courses, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
        await msg.edit_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_courses"))
    except Exception as e:
        await msg.edit_text(f"❌ <b>Lỗi:</b>\n<code>{e}</code>", parse_mode="HTML", reply_markup=build_back_keyboard("menu_main"))


async def conduct_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_html("⏳ <i>Đang tải kết quả điểm rèn luyện...</i>")
    try:
        client = get_client()
        conducts = client.get_conduct_results()
        text = format_conduct_telegram(conducts, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
        await msg.edit_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_conduct"))
    except Exception as e:
        await msg.edit_text(f"❌ <b>Lỗi:</b>\n<code>{e}</code>", parse_mode="HTML", reply_markup=build_back_keyboard("menu_main"))


async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    text = (
        "🆔 <b>THÔNG TIN TÀI KHOẢN TELEGRAM</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"• Chat ID của bạn: <code>{chat_id}</code>\n"
        f"• Tên người dùng: <b>{update.effective_user.full_name}</b>\n\n"
        "💡 <i>Bạn có thể lưu Chat ID này vào file <code>.env</code> để nhận thông báo tự động mỗi sáng.</i>"
    )
    await update.message.reply_html(text, reply_markup=build_back_keyboard("menu_id"))


async def text_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip().lower()
    if any(kw in text for kw in ["hôm nay", "today"]):
        await today_command(update, context)
    elif any(kw in text for kw in ["tuần", "week"]):
        await week_command(update, context)
    elif any(kw in text for kw in ["lịch thi", "thi", "exam"]):
        await exam_command(update, context)
    elif any(kw in text for kw in ["điểm", "bảng điểm", "grade", "gpa"]):
        await grades_command(update, context)
    elif any(kw in text for kw in ["tin nhắn", "message", "inbox", "hộp thư"]):
        await messages_command(update, context)
    elif any(kw in text for kw in ["thông báo", "tin tức", "news"]):
        await news_command(update, context)
    elif any(kw in text for kw in ["học phần", "môn học", "course"]):
        await courses_command(update, context)
    elif any(kw in text for kw in ["rèn luyện", "conduct", "drl"]):
        await conduct_command(update, context)
    elif any(kw in text for kw in ["chat id", "id"]):
        await id_command(update, context)
    else:
        await start_command(update, context)


async def handle_callback_query(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    chat_id = update.effective_chat.id
    data = query.data
    is_auto = chat_id in AUTO_NOTIFICATION_USERS

    if data == "menu_main":
        user = update.effective_user
        cfg = Config.get()
        student_id = cfg.get("STUDENT_ID", "")
        text = get_welcome_card(user.first_name, student_id=student_id)
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_main_menu_keyboard(is_auto))
        return

    if data == "toggle_auto":
        if is_auto:
            AUTO_NOTIFICATION_USERS.discard(chat_id)
            is_auto = False
            status_text = "🔕 <b>Đã TẮT thông báo tự động.</b>"
        else:
            AUTO_NOTIFICATION_USERS.add(chat_id)
            is_auto = True
            status_text = "🔔 <b>Đã BẬT thông báo tự động!</b>\nBot sẽ gửi lịch học mỗi sáng và quét tin nhắn mới."

        user = update.effective_user
        cfg = Config.get()
        student_id = cfg.get("STUDENT_ID", "")
        text = get_welcome_card(user.first_name, student_id=student_id) + f"\n\n{status_text}"
        await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_main_menu_keyboard(is_auto))
        return

    try:
        if data == "menu_today":
            await query.edit_message_text("⏳ <i>Đang kết nối HUSC và lấy lịch học hôm nay...</i>", parse_mode="HTML")
            client = get_client()
            weekly = client.get_weekly_schedule()
            text = format_today_telegram(weekly, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_today"))

        elif data == "menu_week":
            await query.edit_message_text("⏳ <i>Đang tải thời khóa biểu tuần từ HUSC...</i>", parse_mode="HTML")
            client = get_client()
            weekly = client.get_weekly_schedule()
            text = format_weekly_telegram(weekly, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_week"))

        elif data == "menu_exam":
            await query.edit_message_text("⏳ <i>Đang tra cứu lịch thi kết thúc học phần...</i>", parse_mode="HTML")
            client = get_client()
            exams = client.get_exam_schedule()
            text = format_exam_schedule_telegram(exams, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_exam"))

        elif data == "menu_grades":
            await query.edit_message_text("⏳ <i>Đang tải bảng điểm và kết quả học tập...</i>", parse_mode="HTML")
            client = get_client()
            semesters = client.get_study_results()
            text = format_study_results_telegram(semesters, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_grades"))

        elif data == "menu_conduct":
            await query.edit_message_text("⏳ <i>Đang tải kết quả điểm rèn luyện...</i>", parse_mode="HTML")
            client = get_client()
            conducts = client.get_conduct_results()
            text = format_conduct_telegram(conducts, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_conduct"))

        elif data == "menu_messages":
            await query.edit_message_text("⏳ <i>Đang kiểm tra hộp thư tin nhắn đến...</i>", parse_mode="HTML")
            client = get_client()
            messages = client.get_messages(page=1)
            text = format_messages_telegram(messages, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
            await query.edit_message_text(
                text,
                parse_mode="HTML",
                disable_web_page_preview=True,
                reply_markup=build_back_keyboard("menu_messages")
            )

        elif data == "menu_news":
            await query.edit_message_text("⏳ <i>Đang tải thông báo mới nhất từ trường...</i>", parse_mode="HTML")
            client = get_client()
            news = client.get_news(limit=8)
            text = format_news_telegram(news)
            await query.edit_message_text(
                text,
                parse_mode="HTML",
                disable_web_page_preview=True,
                reply_markup=build_back_keyboard("menu_news")
            )

        elif data == "menu_courses":
            await query.edit_message_text("⏳ <i>Đang tải danh sách học phần học kỳ...</i>", parse_mode="HTML")
            client = get_client()
            courses = client.get_registered_courses()
            text = format_courses_telegram(courses, client.student_info.get("name", "Sinh viên"), client.student_info.get("student_id", ""))
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_courses"))

        elif data == "menu_id":
            text = (
                "🆔 <b>THÔNG TIN TÀI KHOẢN TELEGRAM</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"• Chat ID của bạn: <code>{chat_id}</code>\n"
                f"• Tên người dùng: <b>{update.effective_user.full_name}</b>\n\n"
                "💡 <i>Bạn có thể lưu Chat ID này vào file <code>.env</code> để nhận thông báo tự động mỗi sáng.</i>"
            )
            await query.edit_message_text(text, parse_mode="HTML", reply_markup=build_back_keyboard("menu_id"))

    except Exception as e:
        await query.edit_message_text(
            f"❌ <b>Đã xảy ra lỗi:</b>\n<code>{e}</code>",
            parse_mode="HTML",
            reply_markup=build_back_keyboard("menu_main")
        )


async def periodic_check_task(context: ContextTypes.DEFAULT_TYPE):
    """Tác vụ chạy ngầm định kỳ quét tin nhắn mới và gửi cho các user đã bật thông báo."""
    if not AUTO_NOTIFICATION_USERS:
        return

    try:
        client = get_client()
        messages = client.get_messages(page=1)
        unread_new = [m for m in messages if m.get("is_unread") and m.get("id") not in LAST_NOTIFIED_MESSAGE_IDS]

        if unread_new:
            for m in unread_new:
                LAST_NOTIFIED_MESSAGE_IDS.add(m.get("id"))

            text = (
                "🔴 <b>BẠN CÓ TIN NHẮN MỚI TỪ HUSC!</b>\n"
                "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            )
            import html as py_html
            for m in unread_new:
                sub = py_html.escape(str(m.get('subject', '')))
                snd = py_html.escape(str(m.get('sender', '')))
                tm = py_html.escape(str(m.get('time', '')))
                text += (
                    f"✉️ <b>{sub}</b>\n"
                    f"  ├ 👤 Người gửi: <b>{snd}</b>\n"
                    f"  ├ 🕒 Thời gian: <code>{tm}</code>\n"
                    f"  └ 🔗 <a href='{m.get('link')}'>Xem chi tiết trên HUSC</a>\n\n"
                )

            for cid in list(AUTO_NOTIFICATION_USERS):
                try:
                    await context.bot.send_message(
                        chat_id=cid,
                        text=text,
                        parse_mode="HTML",
                        disable_web_page_preview=True
                    )
                except Exception:
                    pass
    except Exception:
        pass


def register_bot_handlers(application):
    """Đăng ký toàn bộ CommandHandler, CallbackQueryHandler và MessageHandler vào Application."""
    # Commands
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("today", today_command))
    application.add_handler(CommandHandler("week", week_command))
    application.add_handler(CommandHandler("exam", exam_command))
    application.add_handler(CommandHandler("grades", grades_command))
    application.add_handler(CommandHandler("messages", messages_command))
    application.add_handler(CommandHandler("news", news_command))
    application.add_handler(CommandHandler("courses", courses_command))
    application.add_handler(CommandHandler("conduct", conduct_command))
    application.add_handler(CommandHandler("id", id_command))

    # Callback Query (Buttons)
    application.add_handler(CallbackQueryHandler(handle_callback_query))

    # Text router
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_router))

