"""
Parser bóc tách Thời khóa biểu tuần từ /TimeTable/Week
"""

from typing import List, Dict, Any
from bs4 import BeautifulSoup


def parse_weekly_schedule(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")
    if not table:
        return []

    rows = table.find_all("tr")
    if not rows:
        return []

    header_th = rows[0].find_all(["th", "td"])
    days = [th.get_text(" ", strip=True) for th in header_th]

    items = []
    current_session = "Chưa rõ"

    for r in rows[1:]:
        tds = r.find_all("td")
        if len(tds) == 1 and tds[0].has_attr("colspan"):
            current_session = tds[0].get_text(strip=True)
            continue

        for col_idx, td in enumerate(tds):
            dl = td.find("dl")
            if not dl:
                continue

            day_name = days[col_idx] if col_idx < len(days) else f"Cột {col_idx+1}"

            dt_a = dl.find("dt").find("a") if dl.find("dt") else None
            course_title = dt_a.get_text(strip=True) if dt_a else (dl.find("dt").get_text(strip=True) if dl.find("dt") else "")
            course_url = dt_a.get("href", "") if dt_a else ""

            course_code = ""
            course_group = ""
            if course_url:
                parts = course_url.strip("/").split(".")
                if len(parts) >= 2:
                    course_code = parts[-2]
                    course_group = parts[-1]

            periods = ""
            room = ""
            lecturer = ""

            for dd in dl.find_all("dd"):
                text = dd.get_text(" ", strip=True)
                strong = dd.find("strong")
                val = strong.get_text(strip=True) if strong else ""
                if "Tiết:" in text:
                    periods = val or text.replace("- Tiết:", "").strip()
                elif "Phòng:" in text:
                    room = val or text.replace("- Phòng:", "").strip()
                elif "Giáo viên:" in text:
                    lecturer = val or text.replace("- Giáo viên:", "").strip()

            items.append({
                "course_name": course_title,
                "course_code": course_code,
                "class_group": course_group,
                "day_of_week": day_name,
                "session": current_session,
                "periods": periods,
                "room": room,
                "lecturer": lecturer,
                "course_url": course_url
            })

    return items
