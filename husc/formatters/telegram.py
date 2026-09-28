"""
Định dạng tin nhắn HTML, Card và Tree-View cho Telegram Bot
"""

import html
import datetime
from datetime import timezone, timedelta
from typing import List, Dict, Any, Optional
from ..periods import get_period_time_range

# Múi giờ chuẩn Việt Nam (UTC+7 / Asia/Ho_Chi_Minh)
VN_TZ = timezone(timedelta(hours=7))


def get_vietnam_now() -> datetime.datetime:
    """Lấy thời điểm hiện tại theo múi giờ Việt Nam (UTC+7) trên mọi môi trường (Local / Vercel Serverless)."""
    return datetime.datetime.now(timezone.utc).astimezone(VN_TZ)


def get_vietnam_today() -> datetime.date:
    """Lấy ngày hiện tại theo múi giờ Việt Nam (UTC+7)."""
    return get_vietnam_now().date()


def esc(val: Any) -> str:
    """Escape các ký tự đặc biệt HTML (<, >, &) để tránh lỗi parse của Telegram Bot API."""
    if val is None:
        return ""
    return html.escape(str(val).strip())


def get_welcome_card(user_name: str, student_name: str = "", student_id: str = "") -> str:
    now_vn = get_vietnam_now()
    weekday_vn = {
        0: "Thứ Hai", 1: "Thứ Ba", 2: "Thứ Tư", 3: "Thứ Năm",
        4: "Thứ Sáu", 5: "Thứ Bảy", 6: "Chủ Nhật"
    }
    w_name = weekday_vn.get(now_vn.weekday(), "")
    now_str = f"{w_name}, {now_vn.strftime('%d/%m/%Y')}"

    card = (
        "🎓 <b>HUSC STUDENT PORTAL ASSISTANT</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    )
    if student_name and student_id:
        card += f"👤 Sinh viên: <b>{esc(student_name)}</b>\n"
        card += f"🆔 Mã SV: <code>{esc(student_id)}</code>\n"
    else:
        card += f"👋 Xin chào <b>{esc(user_name)}</b>!\n"

    card += (
        f"🕒 <i>{now_str}</i>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "✨ <i>Trợ lý tra cứu Thời khóa biểu, Lịch thi, Điểm số, Tin nhắn & Thông báo HUSC.</i>\n\n"
        "👇 <b>Chọn một chức năng bên dưới:</b>"
    )
    return card


def format_weekly_telegram(weekly_items: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not weekly_items:
        return (
            f"👤 <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "⚠ <i>Hiện không có lịch học trong tuần này (hoặc đang trong kỳ nghỉ).</i>"
        )

    msg = (
        "🗓 <b>THỜI KHÓA BIỂU TUẦN NÀY</b>\n"
        f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    )

    days_dict: Dict[str, List[Dict[str, Any]]] = {}
    for item in weekly_items:
        day = item.get("day_of_week", "Khác")
        if day not in days_dict:
            days_dict[day] = []
        days_dict[day].append(item)

    for day, items in days_dict.items():
        msg += f"\n📅 <b>{esc(day.upper())}</b>\n"
        for it in items:
            session_raw = it.get("session", "").upper()
            session_emoji = "🌅" if "SÁNG" in session_raw else ("🌇" if "CHIỀU" in session_raw else "🌙")
            periods_raw = it.get("periods", "")
            time_range = get_period_time_range(periods_raw)

            msg += f"{session_emoji} <b>{esc(it.get('course_name'))}</b>\n"
            if time_range:
                msg += f"  ├ ⏰ Thời gian: <b>{esc(time_range)}</b> <i>(Tiết {esc(periods_raw)})</i>\n"
            else:
                msg += f"  ├ ⏰ Tiết học: <b>{esc(periods_raw)}</b>\n"
            msg += f"  ├ 📍 Phòng: <code>{esc(it.get('room'))}</code>\n"
            if it.get("lecturer"):
                msg += f"  └ 👨‍🏫 GV: <b>{esc(it.get('lecturer'))}</b>\n"
            else:
                msg += "  └ 🏫 HUSC Portal\n"

    return msg.strip()


def format_today_telegram(weekly_items: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "", target_date: Optional[datetime.date] = None) -> str:
    # Luôn lấy ngày hiện tại chuẩn giờ Việt Nam (UTC+7)
    if target_date is None:
        target_date = get_vietnam_today()

    target_str_full = target_date.strftime("%d/%m/%Y")
    target_str_short = target_date.strftime("%d/%m")

    today_items = []
    for item in weekly_items:
        day_str = str(item.get("day_of_week", ""))
        if target_str_full in day_str or target_str_short in day_str:
            today_items.append(item)

    if not today_items:
        weekday_map = {
            0: ["thứ 2", "thứ hai", "t2", "thu 2", "thu hai"],
            1: ["thứ 3", "thứ ba", "t3", "thu 3", "thu ba"],
            2: ["thứ 4", "thứ tư", "t4", "thu 4", "thu tu"],
            3: ["thứ 5", "thứ năm", "t5", "thu 5", "thu nam"],
            4: ["thứ 6", "thứ sáu", "t6", "thu 6", "thu sau"],
            5: ["thứ 7", "thứ bảy", "t7", "thu 7", "thu bay"],
            6: ["chủ nhật", "cn", "chu nhat"],
        }
        keywords = weekday_map.get(target_date.weekday(), [])
        for item in weekly_items:
            day_lower = str(item.get("day_of_week", "")).lower()
            if any(kw in day_lower for kw in keywords) and item not in today_items:
                today_items.append(item)

    if not today_items:
        return (
            f"📅 <b>LỊCH HỌC HÔM NAY ({target_str_full})</b>\n"
            f"👤 Sinh viên: <b>{esc(student_name)}</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "🎉 <i>Hôm nay bạn không có lịch học nào!\nHãy nghỉ ngơi hoặc tự ôn tập nhé.</i>"
        )

    day_header = today_items[0].get("day_of_week", f"Hôm nay {target_str_full}")
    msg = (
        f"📅 <b>LỊCH HỌC HÔM NAY ({esc(day_header)})</b>\n"
        f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    )

    for it in today_items:
        session_raw = it.get("session", "").upper()
        session_emoji = "🌅" if "SÁNG" in session_raw else ("🌇" if "CHIỀU" in session_raw else "🌙")
        periods_raw = it.get("periods", "")
        time_range = get_period_time_range(periods_raw)

        msg += f"\n{session_emoji} [<b>{esc(it.get('session'))}</b>] <b>{esc(it.get('course_name'))}</b>\n"
        if time_range:
            msg += f"  ├ ⏰ Thời gian: <b>{esc(time_range)}</b> <i>(Tiết {esc(periods_raw)})</i>\n"
        else:
            msg += f"  ├ ⏰ Tiết học: <b>{esc(periods_raw)}</b>\n"
        msg += f"  ├ 📍 Phòng học: <code>{esc(it.get('room'))}</code>\n"
        if it.get("lecturer"):
            msg += f"  └ 👨‍🏫 Giảng viên: <b>{esc(it.get('lecturer'))}</b>\n"
        else:
            msg += "  └ 🏫 HUSC Portal\n"

    return msg.strip()


def format_exam_schedule_telegram(exams: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not exams:
        return (
            "🎯 <b>LỊCH THI KẾT THÚC HỌC PHẦN</b>\n"
            f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "🏖️ <i>Hiện tại chưa có lịch thi kết thúc học phần nào được công bố.</i>"
        )

    msg = (
        "🎯 <b>LỊCH THI KẾT THÚC HỌC PHẦN</b>\n"
        f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    for idx, ex in enumerate(exams, 1):
        msg += f"📝 <b>{idx}. {esc(ex.get('course_name'))}</b>\n"
        msg += f"  ├ 📅 Ngày thi: <b>{esc(ex.get('exam_date'))}</b> (Giờ: <code>{esc(ex.get('exam_time'))}</code>)\n"
        msg += f"  ├ 📍 Phòng thi: <code>{esc(ex.get('room'))}</code>\n"
        if ex.get("exam_type"):
            msg += f"  ├ 📌 Hình thức: {esc(ex.get('exam_type'))}\n"
        msg += f"  └ 🔢 Lần thi: {esc(ex.get('exam_turn'))}\n\n"

    return msg.strip()


def format_study_results_telegram(semesters: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not semesters:
        return (
            "📊 <b>KẾT QUẢ HỌC TẬP & BẢNG ĐIỂM</b>\n"
            f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "⚠ <i>Không tìm thấy dữ liệu kết quả học tập.</i>"
        )

    msg = (
        "📊 <b>KẾT QUẢ HỌC TẬP QUA CÁC HỌC KỲ</b>\n"
        f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    )

    for sem in semesters[-2:]:
        msg += f"\n🏆 <b>{esc(sem.get('title'))}</b>\n"
        for c in sem.get("courses", []):
            letter = c.get("score_letter", "-")
            s10 = c.get("score_10", "-")
            s4 = c.get("score_4", "-")
            msg += f"• <b>{esc(c.get('name'))}</b> ({esc(c.get('credits'))} TC)\n"
            msg += f"   └ Điểm: <b>{esc(s10)}</b> (Thang 10) | <b>{esc(letter)}</b> (Thang 4: <code>{esc(s4)}</code>)\n"

    msg += "\n💡 <i>(Hiển thị các học kỳ gần nhất)</i>"
    return msg.strip()


def format_conduct_telegram(conducts: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not conducts:
        return "🎖️ <i>Chưa có dữ liệu điểm rèn luyện.</i>"

    msg = (
        "🎖️ <b>KẾT QUẢ ĐIỂM RÈN LUYỆN</b>\n"
        f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    for c in conducts:
        rank = c.get("rank", "")
        emoji_rank = "🌟" if "Xuất sắc" in rank else ("🥇" if "Tốt" in rank else "🥈")
        msg += f"{emoji_rank} <b>{esc(c.get('semester'))}</b>\n"
        msg += f"  ├ 🎯 Điểm rèn luyện: <b>{esc(c.get('score'))} điểm</b>\n"
        msg += f"  ├ 🏅 Xếp loại: <b>{esc(rank)}</b>\n"
        msg += f"  └ 👨‍🏫 CVHT: {esc(c.get('teacher'))}\n\n"

    return msg.strip()


def format_courses_telegram(courses: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not courses:
        return "⚠ <i>Không tìm thấy danh sách học phần đã đăng ký.</i>"

    msg = (
        "📚 <b>CÁC HỌC PHẦN ĐÃ ĐĂNG KÝ (HỌC KỲ)</b>\n"
        f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    total_credits = 0
    for idx, c in enumerate(courses, 1):
        try:
            total_credits += int(c.get("credits", "0"))
        except ValueError:
            pass

        msg += f"<b>{idx}. {esc(c.get('course_name'))}</b>\n"
        msg += f"  ├ 📑 Số tín chỉ: <b>{esc(c.get('credits'))}</b> TC\n"
        if c.get("lecturer"):
            msg += f"  ├ 👨‍🏫 GV: {esc(c.get('lecturer'))}\n"
        if c.get("schedule"):
            msg += f"  ├ 🗓 Lịch: <code>{esc(c.get('schedule'))}</code>\n"
        if c.get("tuition"):
            msg += f"  └ 💰 Học phí: <b>{esc(c.get('tuition'))} đ</b>\n"
        msg += "\n"

    msg += f"📊 <b>Tổng số môn:</b> {len(courses)} | <b>Tổng tín chỉ:</b> {total_credits} TC"
    return msg.strip()


def format_messages_telegram(messages: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "", limit: int = 6) -> str:
    if not messages:
        return (
            f"👤 <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "📭 <i>Hộp thư đến của bạn hiện không có tin nhắn nào.</i>"
        )

    unread_count = sum(1 for m in messages if m.get("is_unread"))
    msg = (
        "📬 <b>HỘP THƯ TIN NHẮN HUSC</b>\n"
        f"👤 Sinh viên: <b>{esc(student_name)}</b> (<code>{esc(student_id)}</code>)\n"
    )
    if unread_count > 0:
        msg += f"🔴 <b>Có {unread_count} tin nhắn CHƯA ĐỌC!</b>\n"
    msg += "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

    for idx, m in enumerate(messages[:limit], 1):
        tag = "🔴 [MỚI] " if m.get("is_unread") else "✉️ "
        sender = m.get("sender", "Không rõ")
        subject = m.get("subject", "Không có tiêu đề")
        time_str = m.get("time", "")
        link = m.get("link", "")

        if link:
            msg += f"{tag}<b><a href='{link}'>{esc(subject)}</a></b>\n"
        else:
            msg += f"{tag}<b>{esc(subject)}</b>\n"
        msg += f"  ├ 👤 Người gửi: <b>{esc(sender)}</b>\n"
        msg += f"  └ 🕒 Thời gian: <code>{esc(time_str)}</code>\n\n"

    if len(messages) > limit:
        msg += f"<i>(Hiển thị {limit}/{len(messages)} tin nhắn gần nhất)</i>"

    return msg.strip()


def format_news_telegram(news_items: List[Dict[str, Any]], limit: int = 6) -> str:
    if not news_items:
        return "📢 <i>Hiện không có thông báo mới nào từ nhà trường.</i>"

    msg = (
        "📢 <b>THÔNG BÁO MỚI TỪ NHÀ TRƯỜNG</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    for idx, item in enumerate(news_items[:limit], 1):
        title = item.get("title", "")
        time_str = item.get("time", "")
        link = item.get("link", "")

        msg += f"🔹 <b><a href='{link}'>{esc(title)}</a></b>\n"
        if time_str:
            msg += f"  └ 🕒 Ngày đăng: <code>{esc(time_str)}</code>\n\n"
        else:
            msg += "\n"

    return msg.strip()

