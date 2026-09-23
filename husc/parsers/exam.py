"""
Parser bóc tách Lịch thi kết thúc học phần từ /Studying/ScheduleOfExam
"""

from typing import List, Dict, Any
from bs4 import BeautifulSoup


def parse_exam_schedule(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")
    if not table:
        return []

    exams = []
    for r in table.find_all("tr")[1:]:
        tds = [td.get_text(" ", strip=True) for td in r.find_all("td")]
        if len(tds) >= 6:
            stt = tds[0]
            if not stt.isdigit():
                continue
            exams.append({
                "stt": stt,
                "course_name": tds[1],
                "exam_turn": tds[2],
                "exam_date": tds[3],
                "exam_time": tds[4],
                "room": tds[5],
                "exam_type": tds[6] if len(tds) > 6 else ""
            })

    return exams
