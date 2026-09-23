"""
Parser bóc tách Kết quả học tập (/Statistics/StudyResult) & Điểm rèn luyện (/Statistics/Conduct)
"""

from typing import List, Dict, Any
from bs4 import BeautifulSoup


def parse_study_results(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")
    if not table:
        return []

    semesters = []
    current_sem = None

    for r in table.find_all("tr"):
        tds = r.find_all(["td", "th"])
        text_row = " ".join(c.get_text(" ", strip=True) for c in tds)

        if "Học kỳ:" in text_row and "Năm học:" in text_row:
            current_sem = {
                "title": text_row,
                "courses": []
            }
            semesters.append(current_sem)
            continue

        if current_sem is not None and len(tds) >= 6:
            code = tds[0].get_text(strip=True)
            name = tds[1].get_text(strip=True)
            credits = tds[2].get_text(strip=True)

            if code == "Mã học phần" or "Tên học phần" in name:
                continue

            score_10 = tds[5].get_text(strip=True) if len(tds) > 5 else ""
            score_letter = tds[6].get_text(strip=True) if len(tds) > 6 else ""
            score_4 = tds[7].get_text(strip=True) if len(tds) > 7 else ""

            if code and name:
                current_sem["courses"].append({
                    "code": code,
                    "name": name,
                    "credits": credits,
                    "score_10": score_10,
                    "score_letter": score_letter,
                    "score_4": score_4
                })

    return semesters


def parse_conduct_results(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")
    if not table:
        return []

    results = []
    for r in table.find_all("tr")[1:]:
        tds = [td.get_text(strip=True) for td in r.find_all("td")]
        if len(tds) >= 5:
            results.append({
                "semester": tds[0],
                "class_name": tds[1],
                "teacher": tds[2],
                "score": tds[3],
                "rank": tds[4]
            })

    return results
