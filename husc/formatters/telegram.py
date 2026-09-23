"""
Định dạng tin nhắn HTML, Card và Tree-View cho Telegram Bot
"""

import datetime
from typing import List, Dict, Any, Optional
from ..periods import get_period_time_range


def get_welcome_card(user_name: str, student_name: str = "", student_id: str = "") -> str:
    now_str = datetime.datetime.now().strftime("%A, %d/%m/%Y")
    card = (
        "🎓 <b>HUSC STUDENT PORTAL ASSISTANT</b>\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    )
    if student_name and student_id:
        card += f"👤 Sinh viên: <b>{student_name}</b>\n"
        card += f"🆔 Mã SV: <code>{student_id}</code>\n"
    else:
        card += f"👋 Xin chào <b>{user_name}</b>!\n"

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
            f"👤 <b>{student_name}</b> (<code>{student_id}</code>)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "⚠ <i>Hiện không có lịch học trong tuần này (hoặc đang trong kỳ nghỉ).</i>"
        )

    msg = (
        "🗓 <b>THỜI KHÓA BIỂU TUẦN NÀY</b>\n"
        f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    )

    days_dict: Dict[str, List[Dict[str, Any]]] = {}
    for item in weekly_items:
        day = item.get("day_of_week", "Khác")
        if day not in days_dict:
            days_dict[day] = []
        days_dict[day].append(item)

    for day, items in days_dict.items():
        msg += f"\n📅 <b>{day.upper()}</b>\n"
        for it in items:
            session_raw = it.get("session", "").upper()
            session_emoji = "🌅" if "SÁNG" in session_raw else ("🌇" if "CHIỀU" in session_raw else "🌙")
            periods_raw = it.get("periods", "")
            time_range = get_period_time_range(periods_raw)

            msg += f"{session_emoji} <b>{it.get('course_name')}</b>\n"
            if time_range:
                msg += f"  ├ ⏰ Thời gian: <b>{time_range}</b> <i>(Tiết {periods_raw})</i>\n"
            else:
                msg += f"  ├ ⏰ Tiết học: <b>{periods_raw}</b>\n"
            msg += f"  ├ 📍 Phòng: <code>{it.get('room')}</code>\n"
            if it.get("lecturer"):
                msg += f"  └ 👨‍🏫 GV: <b>{it.get('lecturer')}</b>\n"
            else:
                msg += "  └ 🏫 HUSC Portal\n"

    return msg.strip()


def format_today_telegram(weekly_items: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "", target_date: Optional[datetime.date] = None) -> str:
    if target_date is None:
        target_date = datetime.date.today()

    target_str = target_date.strftime("%d/%m/%Y")

    today_items = []
    for item in weekly_items:
        day_str = item.get("day_of_week", "")
        if target_str in day_str:
            today_items.append(item)

    if not today_items:
        weekday_map = {0: "Thứ 2", 1: "Thứ 3", 2: "Thứ 4", 3: "Thứ 5", 4: "Thứ 6", 5: "Thứ 7", 6: "Chủ nhật"}
        w_name = weekday_map.get(target_date.weekday(), "")
        for item in weekly_items:
            if w_name in item.get("day_of_week", "") and item not in today_items:
                today_items.append(item)

    if not today_items:
        return (
            f"📅 <b>LỊCH HỌC HÔM NAY ({target_str})</b>\n"
            f"👤 Sinh viên: <b>{student_name}</b>\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "🎉 <i>Hôm nay bạn không có lịch học nào!\nHãy nghỉ ngơi hoặc tự ôn tập nhé.</i>"
        )

    day_header = today_items[0].get("day_of_week", f"Hôm nay {target_str}")
    msg = (
        f"📅 <b>LỊCH HỌC HÔM NAY ({day_header})</b>\n"
        f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    )

    for it in today_items:
        session_raw = it.get("session", "").upper()
        session_emoji = "🌅" if "SÁNG" in session_raw else ("🌇" if "CHIỀU" in session_raw else "🌙")
        periods_raw = it.get("periods", "")
        time_range = get_period_time_range(periods_raw)

        msg += f"\n{session_emoji} [<b>{it.get('session')}</b>] <b>{it.get('course_name')}</b>\n"
        if time_range:
            msg += f"  ├ ⏰ Thời gian: <b>{time_range}</b> <i>(Tiết {periods_raw})</i>\n"
        else:
            msg += f"  ├ ⏰ Tiết học: <b>{periods_raw}</b>\n"
        msg += f"  ├ 📍 Phòng học: <code>{it.get('room')}</code>\n"
        if it.get("lecturer"):
            msg += f"  └ 👨‍🏫 Giảng viên: <b>{it.get('lecturer')}</b>\n"
        else:
            msg += "  └ 🏫 HUSC Portal\n"

    return msg.strip()



def format_exam_schedule_telegram(exams: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not exams:
        return (
            "🎯 <b>LỊCH THI KẾT THÚC HỌC PHẦN</b>\n"
            f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "🏖️ <i>Hiện tại chưa có lịch thi kết thúc học phần nào được công bố.</i>"
        )

    msg = (
        "🎯 <b>LỊCH THI KẾT THÚC HỌC PHẦN</b>\n"
        f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    for idx, ex in enumerate(exams, 1):
        msg += f"📝 <b>{idx}. {ex.get('course_name')}</b>\n"
        msg += f"  ├ 📅 Ngày thi: <b>{ex.get('exam_date')}</b> (Giờ: <code>{ex.get('exam_time')}</code>)\n"
        msg += f"  ├ 📍 Phòng thi: <code>{ex.get('room')}</code>\n"
        if ex.get("exam_type"):
            msg += f"  ├ 📌 Hình thức: {ex.get('exam_type')}\n"
        msg += f"  └ 🔢 Lần thi: {ex.get('exam_turn')}\n\n"

    return msg.strip()


def format_study_results_telegram(semesters: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not semesters:
        return (
            "📊 <b>KẾT QUẢ HỌC TẬP & BẢNG ĐIỂM</b>\n"
            f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "⚠ <i>Không tìm thấy dữ liệu kết quả học tập.</i>"
        )

    msg = (
        "📊 <b>KẾT QUẢ HỌC TẬP QUA CÁC HỌC KỲ</b>\n"
        f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    )

    for sem in semesters[-2:]:
        msg += f"\n🏆 <b>{sem.get('title')}</b>\n"
        for c in sem.get("courses", []):
            letter = c.get("score_letter", "-")
            s10 = c.get("score_10", "-")
            s4 = c.get("score_4", "-")
            msg += f"• <b>{c.get('name')}</b> ({c.get('credits')} TC)\n"
            msg += f"   └ Điểm: <b>{s10}</b> (Thang 10) | <b>{letter}</b> (Thang 4: <code>{s4}</code>)\n"

    msg += "\n💡 <i>(Hiển thị các học kỳ gần nhất)</i>"
    return msg.strip()


def format_conduct_telegram(conducts: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not conducts:
        return "🎖️ <i>Chưa có dữ liệu điểm rèn luyện.</i>"

    msg = (
        "🎖️ <b>KẾT QUẢ ĐIỂM RÈN LUYỆN</b>\n"
        f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    for c in conducts:
        rank = c.get("rank", "")
        emoji_rank = "🌟" if "Xuất sắc" in rank else ("🥇" if "Tốt" in rank else "🥈")
        msg += f"{emoji_rank} <b>{c.get('semester')}</b>\n"
        msg += f"  ├ 🎯 Điểm rèn luyện: <b>{c.get('score')} điểm</b>\n"
        msg += f"  ├ 🏅 Xếp loại: <b>{rank}</b>\n"
        msg += f"  └ 👨‍🏫 CVHT: {c.get('teacher')}\n\n"

    return msg.strip()


def format_courses_telegram(courses: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "") -> str:
    if not courses:
        return "⚠ <i>Không tìm thấy danh sách học phần đã đăng ký.</i>"

    msg = (
        "📚 <b>CÁC HỌC PHẦN ĐÃ ĐĂNG KÝ (HỌC KỲ)</b>\n"
        f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )

    total_credits = 0
    for idx, c in enumerate(courses, 1):
        try:
            total_credits += int(c.get("credits", "0"))
        except ValueError:
            pass

        msg += f"<b>{idx}. {c.get('course_name')}</b>\n"
        msg += f"  ├ 📑 Số tín chỉ: <b>{c.get('credits')}</b> TC\n"
        if c.get("lecturer"):
            msg += f"  ├ 👨‍🏫 GV: {c.get('lecturer')}\n"
        if c.get("schedule"):
            msg += f"  ├ 🗓 Lịch: <code>{c.get('schedule')}</code>\n"
        if c.get("tuition"):
            msg += f"  └ 💰 Học phí: <b>{c.get('tuition')} đ</b>\n"
        msg += "\n"

    msg += f"📊 <b>Tổng số môn:</b> {len(courses)} | <b>Tổng tín chỉ:</b> {total_credits} TC"
    return msg.strip()


def format_messages_telegram(messages: List[Dict[str, Any]], student_name: str = "Sinh viên", student_id: str = "", limit: int = 6) -> str:
    if not messages:
        return (
            f"👤 <b>{student_name}</b> (<code>{student_id}</code>)\n"
            "━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "📭 <i>Hộp thư đến của bạn hiện không có tin nhắn nào.</i>"
        )

    unread_count = sum(1 for m in messages if m.get("is_unread"))
    msg = (
        "📬 <b>HỘP THƯ TIN NHẮN HUSC</b>\n"
        f"👤 Sinh viên: <b>{student_name}</b> (<code>{student_id}</code>)\n"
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
            msg += f"{tag}<b><a href='{link}'>{subject}</a></b>\n"
        else:
            msg += f"{tag}<b>{subject}</b>\n"
        msg += f"  ├ 👤 Người gửi: <b>{sender}</b>\n"
        msg += f"  └ 🕒 Thời gian: <code>{time_str}</code>\n\n"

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

        msg += f"🔹 <b><a href='{link}'>{title}</a></b>\n"
        if time_str:
            msg += f"  └ 🕒 Ngày đăng: <code>{time_str}</code>\n\n"
        else:
            msg += "\n"

    return msg.strip()
