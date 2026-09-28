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
            sender = tds[1].get_text(strip=True)
            a_tag = tds[2].find("a")
            subject = a_tag.get_text(strip=True) if a_tag else tds[2].get_text(strip=True)

            # Bỏ qua dòng tiêu đề bảng nếu có
            if not sender or not subject or "Người gửi" in sender or "Tiêu đề" in subject:
                continue

            input_cb = tds[0].find("input")
            msg_id = input_cb.get("value", "") if input_cb else ""
            classes = (input_cb.get("class") or []) if input_cb else []

            # Nhận diện tin nhắn chưa đọc: qua class, thẻ in đậm <b>/<strong>, hoặc class của dòng <tr>
            is_unread = not ("read" in classes)
            row_classes = r.get("class") or []
            if "unread" in row_classes or "not-read" in row_classes or "bold" in row_classes:
                is_unread = True
            if tds[2].find(["b", "strong"]) is not None or tds[1].find(["b", "strong"]) is not None:
                is_unread = True

            link = a_tag.get("href", "") if a_tag else ""
            if link:
                full_link = f"{BASE_URL}{link}" if link.startswith("/") else link
            elif msg_id:
                full_link = f"{BASE_URL}/message/detail/{msg_id}"
            else:
                full_link = f"{BASE_URL}/message/inbox"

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

    # Tìm kiếm các đường link bài viết có chứa /News/Content/
    for a in soup.find_all("a", href=True):
        if "/News/Content/" in a["href"]:
            title = a.get_text(strip=True)
            if not title:
                continue
            link = a["href"]
            full_link = f"{BASE_URL}{link}" if link.startswith("/") else link
            
            # Tìm thời gian đăng kèm theo nếu có
            parent = a.parent
            small = parent.find("small") if parent else None
            time_str = small.get_text(strip=True).strip("[]") if small else ""

            news_item = {
                "title": title,
                "time": time_str,
                "link": full_link
            }
            if news_item not in news_list:
                news_list.append(news_item)
            if len(news_list) >= limit:
                break

    return news_list
