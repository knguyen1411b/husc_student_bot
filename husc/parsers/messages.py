"""
Parser bóc tách Tin nhắn hộp thư (/message/inbox) & Thông báo trường (/News)
"""

from typing import List, Dict, Any
from bs4 import BeautifulSoup

BASE_URL = "https://student.husc.edu.vn"


def parse_inbox_messages(html: str) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table")
    if not table:
        return []

    messages = []
    for r in table.find_all("tr"):
        tds = r.find_all("td")
        if len(tds) >= 4:
            input_cb = tds[0].find("input")
            msg_id = input_cb.get("value", "") if input_cb else ""
            is_unread = not (input_cb and "read" in input_cb.get("class", []))

            sender = tds[1].get_text(strip=True)
            a_tag = tds[2].find("a")
            subject = a_tag.get_text(strip=True) if a_tag else tds[2].get_text(strip=True)
            link = a_tag.get("href", "") if a_tag else ""
            full_link = f"{BASE_URL}{link}" if link.startswith("/") else link
            time_str = tds[3].get_text(strip=True)

            messages.append({
                "id": msg_id,
                "sender": sender,
                "subject": subject,
                "time": time_str,
                "link": full_link,
                "is_unread": is_unread
            })

    return messages


def parse_school_news(html: str, limit: int = 10) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, "html.parser")
    news_list = []

    for p in soup.find_all("p"):
        a = p.find("a", href=True)
        small = p.find("small")
        if a and "/News/Content/" in a["href"]:
            title = a.get_text(strip=True)
            link = a["href"]
            full_link = f"{BASE_URL}{link}" if link.startswith("/") else link
            time_str = small.get_text(strip=True).strip("[]") if small else ""

            news_list.append({
                "title": title,
                "time": time_str,
                "link": full_link
            })
            if len(news_list) >= limit:
                break

    return news_list
