"""
Core HTTP Client tương tác với cổng sinh viên https://student.husc.edu.vn
"""

import requests
from bs4 import BeautifulSoup
from typing import Dict, List, Optional, Any

from .parsers import (
    parse_weekly_schedule,
    parse_registered_courses,
    parse_exam_schedule,
    parse_study_results,
    parse_conduct_results,
    parse_inbox_messages,
    parse_school_news,
)


class HUSCClient:
    BASE_URL = "https://student.husc.edu.vn"
    LOGIN_URL = f"{BASE_URL}/Account/Login"
    HOME_URL = f"{BASE_URL}/Home/Index"
    TIMETABLE_WEEK_URL = f"{BASE_URL}/TimeTable/Week"
    TIMETABLE_SEMESTER_URL = f"{BASE_URL}/TimeTable"
    REGISTERED_COURSES_URL = f"{BASE_URL}/Studying/RegisteredCourses"
    EXAM_SCHEDULE_URL = f"{BASE_URL}/Studying/ScheduleOfExam"
    STUDY_RESULTS_URL = f"{BASE_URL}/Statistics/StudyResult"
    CONDUCT_URL = f"{BASE_URL}/Statistics/Conduct"
    MESSAGE_INBOX_URL = f"{BASE_URL}/message/inbox"
    NEWS_URL = f"{BASE_URL}/News"

    def __init__(self, timeout: int = 20):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7",
            "Origin": self.BASE_URL,
            "Referer": self.LOGIN_URL,
        })
        self.timeout = timeout
        self.is_logged_in = False
        self.student_info: Dict[str, str] = {}

    def get_verification_token(self) -> Optional[str]:
        """Lấy token xác thực __RequestVerificationToken từ trang đăng nhập."""
        try:
            res = self.session.get(self.LOGIN_URL, timeout=self.timeout)
            res.raise_for_status()
            soup = BeautifulSoup(res.text, "html.parser")
            token_input = soup.find("input", {"name": "__RequestVerificationToken"})
            if token_input and token_input.get("value"):
                return token_input["value"]
            return None
        except Exception as e:
            raise RuntimeError(f"Lỗi khi kết nối tới trang đăng nhập HUSC: {e}")

    def login(self, student_id: str, password: str) -> bool:
        """Đăng nhập vào hệ thống sinh viên HUSC."""
        token = self.get_verification_token()
        if not token:
            raise RuntimeError("Không tìm thấy __RequestVerificationToken từ hệ thống HUSC.")

        payload = {
            "__RequestVerificationToken": token,
            "loginID": student_id.strip(),
            "password": password
        }

        res = self.session.post(
            self.LOGIN_URL,
            data=payload,
            allow_redirects=True,
            timeout=self.timeout
        )

        soup = BeautifulSoup(res.text, "html.parser")

        # Kiểm tra thông báo lỗi từ server nếu có
        error_elem = soup.find("span", class_="text-danger") or soup.find("div", class_="validation-summary-errors")
        if error_elem and error_elem.text.strip():
            err_msg = error_elem.text.strip()
            raise ValueError(f"Đăng nhập thất bại: {err_msg}")

        if "/Account/Login" in res.url and "Đăng nhập" in (soup.title.text if soup.title else ""):
            raise ValueError("Đăng nhập không thành công. Vui lòng kiểm tra lại Mã SV hoặc Mật khẩu.")

        self.is_logged_in = True
        self._extract_student_info(soup, student_id)
        return True

    def _extract_student_info(self, soup: BeautifulSoup, student_id: str) -> Dict[str, str]:
        """Trích xuất tên và thông tin sinh viên từ giao diện."""
        info = {"student_id": student_id, "name": "Sinh viên"}

        name_tag = soup.find("h5")
        if name_tag and name_tag.get_text(strip=True):
            info["name"] = name_tag.get_text(strip=True)
        else:
            for a in soup.find_all("a"):
                if "Lý lịch cá nhân" in a.text:
                    parent = a.find_parent("div")
                    if parent:
                        h5 = parent.find("h5")
                        if h5:
                            info["name"] = h5.get_text(strip=True)
                            break

        self.student_info = info
        return info

    def get_weekly_schedule(self) -> List[Dict[str, Any]]:
        """Lấy thời khóa biểu học tập trong tuần hiện tại (/TimeTable/Week)."""
        if not self.is_logged_in:
            raise PermissionError("Bạn cần đăng nhập trước khi lấy thời khóa biểu.")

        res = self.session.get(self.TIMETABLE_WEEK_URL, timeout=self.timeout)
        if res.status_code != 200:
            raise RuntimeError(f"Không thể tải thời khóa biểu tuần (Status code: {res.status_code})")

        return parse_weekly_schedule(res.text)

    def get_registered_courses(self) -> List[Dict[str, Any]]:
        """Lấy danh sách các lớp học phần đã đăng ký trong học kỳ (/Studying/RegisteredCourses)."""
        if not self.is_logged_in:
            raise PermissionError("Bạn cần đăng nhập trước khi lấy danh sách học phần.")

        res = self.session.get(self.REGISTERED_COURSES_URL, timeout=self.timeout)
        if res.status_code != 200:
            raise RuntimeError(f"Không thể tải danh sách học phần (Status code: {res.status_code})")

        return parse_registered_courses(res.text)

    def get_exam_schedule(self) -> List[Dict[str, Any]]:
        """Lấy lịch thi kết thúc học phần (/Studying/ScheduleOfExam)."""
        if not self.is_logged_in:
            raise PermissionError("Bạn cần đăng nhập trước khi xem lịch thi.")

        res = self.session.get(self.EXAM_SCHEDULE_URL, timeout=self.timeout)
        if res.status_code != 200:
            raise RuntimeError(f"Không thể tải lịch thi (Status code: {res.status_code})")

        return parse_exam_schedule(res.text)

    def get_study_results(self) -> List[Dict[str, Any]]:
        """Lấy toàn bộ kết quả học tập và bảng điểm qua các kỳ (/Statistics/StudyResult)."""
        if not self.is_logged_in:
            raise PermissionError("Bạn cần đăng nhập trước khi xem kết quả học tập.")

        res = self.session.get(self.STUDY_RESULTS_URL, timeout=self.timeout)
        if res.status_code != 200:
            raise RuntimeError(f"Không thể tải kết quả học tập (Status code: {res.status_code})")

        return parse_study_results(res.text)

    def get_conduct_results(self) -> List[Dict[str, Any]]:
        """Lấy kết quả đánh giá điểm rèn luyện (/Statistics/Conduct)."""
        if not self.is_logged_in:
            raise PermissionError("Bạn cần đăng nhập trước khi xem điểm rèn luyện.")

        res = self.session.get(self.CONDUCT_URL, timeout=self.timeout)
        if res.status_code != 200:
            raise RuntimeError(f"Không thể tải điểm rèn luyện (Status code: {res.status_code})")

        return parse_conduct_results(res.text)

    def get_messages(self, page: int = 1) -> List[Dict[str, Any]]:
        """Lấy danh sách tin nhắn đến từ /message/inbox."""
        if not self.is_logged_in:
            raise PermissionError("Bạn cần đăng nhập trước khi xem tin nhắn.")

        res = None
        try:
            res = self.session.post(
                self.MESSAGE_INBOX_URL,
                data={"page": page, "search": ""},
                headers={"X-Requested-With": "XMLHttpRequest"},
                timeout=self.timeout
            )
        except Exception:
            res = None

        if res is None or res.status_code != 200 or not res.text.strip():
            # Fallback sang phương thức GET nếu POST không được chấp nhận
            res = self.session.get(self.MESSAGE_INBOX_URL, timeout=self.timeout)

        if res.status_code != 200:
            raise RuntimeError(f"Không thể tải tin nhắn (Status code: {res.status_code})")

        return parse_inbox_messages(res.text)

    def get_news(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Lấy danh sách thông báo mới nhất từ nhà trường (/News)."""
        if not self.is_logged_in:
            raise PermissionError("Bạn cần đăng nhập trước khi xem thông báo.")

        res = self.session.get(self.NEWS_URL, timeout=self.timeout)
        if res.status_code != 200:
            raise RuntimeError(f"Không thể tải tin tức/thông báo (Status code: {res.status_code})")

        return parse_school_news(res.text, limit=limit)
