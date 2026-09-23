"""
Parser bóc tách Lớp học phần đã đăng ký từ /Studying/RegisteredCourses
"""

from typing import List, Dict, Any
from bs4 import BeautifulSoup


def parse_registered_courses(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")
    if not table:
        return []

    rows = table.find_all("tr")
    courses = []
    for r in rows:
        tds = r.find_all("td")
        if len(tds) < 7:
            continue

        stt = tds[0].get_text(strip=True)
        if not stt.isdigit():
            continue

        full_name = tds[1].get_text(" ", strip=True)
        credits = tds[2].get_text(strip=True)
        lecturer = tds[4].get_text(strip=True)
        schedule = tds[5].get_text(" ", strip=True)
        start_date = tds[6].get_text(strip=True)
        tuition = tds[7].get_text(strip=True) if len(tds) > 7 else ""

        courses.append({
            "stt": stt,
            "course_name": full_name,
            "credits": credits,
            "lecturer": lecturer,
            "schedule": schedule,
            "start_date": start_date,
            "tuition": tuition
        })

    return courses
