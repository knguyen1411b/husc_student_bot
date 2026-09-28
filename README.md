# 🎓 HUSC Super Assistant Telegram Bot

Trợ lý sinh viên toàn năng tự động đăng nhập cổng thông tin Đại học Khoa học Huế ([student.husc.edu.vn](https://student.husc.edu.vn)) để tra cứu thời khóa biểu, lịch thi, bảng điểm, tin nhắn, thông báo và nhận thông báo tự động.

---

## 🏗️ Cấu trúc Kiến trúc Package (`husc/`)

Dự án được phân chia theo kiến trúc module sạch sẽ (Clean Modular Architecture), tách biệt hoàn toàn giữa phần lõi (Core Client), trích xuất HTML (Parsers), định dạng giao diện (Formatters), và giao tiếp Telegram (Bot Handlers):

```
husc/
├── husc/                          # Package mã nguồn chính
│   ├── __init__.py                # Khởi tạo package & exports
│   ├── config.py                  # Quản lý cấu hình & biến môi trường tập trung
│   ├── client.py                  # Core HTTP Client (Session, Authentication, Token)
│   ├── parsers/                   # Các bộ trích xuất dữ liệu HTML chuyên biệt
│   │   ├── schedule.py            # Trích xuất Thời khóa biểu tuần & kỳ
│   │   ├── courses.py             # Trích xuất Học phần đã đăng ký
│   │   ├── exam.py                # Trích xuất Lịch thi kết thúc học phần
│   │   ├── grades.py              # Trích xuất Bảng điểm & Điểm rèn luyện
│   │   └── messages.py            # Trích xuất Hộp thư tin nhắn & Thông báo trường
│   ├── formatters/                # Bộ định dạng dữ liệu & Card Telegram
│   │   ├── telegram.py            # Định dạng tin nhắn HTML, Card & Tree-View Telegram
│   │   └── exporters.py           # Xuất JSON, CSV, ICS (iCalendar)
│   └── bot/                       # Module Telegram Bot & Webhook
│       ├── keyboards.py           # Xây dựng bàn phím Inline & Điều hướng
│       ├── handlers.py            # Các hàm xử lý lệnh (/start, /today,...) & Callback nút bấm
│       └── notifier.py            # Hàm gửi tin nhắn trực tiếp & thông báo đẩy
│
├── api/                           # Vercel Serverless
│   └── index.py                   # FastAPI Serverless API (/api/cron, /api/webhook)
│
├── periods.json                   # Cấu hình khung giờ bắt đầu & kết thúc từng tiết học
├── telegram_bot.py                # Điểm chạy Bot độc lập (Polling mode trên VPS/Máy tính)
├── vercel.json                    # Cấu hình triển khai Serverless Vercel
├── requirements.txt               # Dependencies
└── README.md                      # Tài liệu dự án


```

---

## 🌟 Tất cả các tính năng

| Chức năng              | Mô tả chi tiết                                                             |
| :--------------------- | :------------------------------------------------------------------------- |
| `📅 LỊCH HÔM NAY`      | Tra cứu môn học, phòng, tiết, giảng viên trong ngày hôm nay.               |
| `🗓 LỊCH TUẦN NÀY`     | Xem toàn bộ thời khóa biểu của tuần hiện tại dạng cây phân cấp.            |
| `🎯 LỊCH THI HỌC KỲ`   | Tra cứu lịch thi kết thúc học phần, ca thi, phòng thi, hình thức thi.      |
| `📊 BẢNG ĐIỂM & GPA`   | Tra cứu kết quả học tập qua các kỳ, điểm hệ 10, điểm chữ và điểm hệ 4.     |
| `🎖️ ĐIỂM RÈN LUYỆN`    | Tra cứu điểm rèn luyện, xếp loại (Xuất sắc / Tốt) và giảng viên chủ nhiệm. |
| `📬 HỘP THƯ TIN NHẮN`  | Xem tin nhắn đến từ giảng viên, phát hiện tin chưa đọc 🔴 `[MỚI]`.         |
| `📢 THÔNG BÁO MỚI`     | Cập nhật các thông báo mới nhất từ nhà trường kèm link trực tiếp.          |
| `📚 HỌC PHẦN ĐÃ ĐK`    | Danh sách các môn học đã đăng ký trong kỳ, tín chỉ, học phí.               |
| `🔔 NHẮC LỊCH TỰ ĐỘNG` | Tự động gửi tin nhắn đẩy khi có tin nhắn mới hoặc lịch học mỗi sáng.       |

---

## 🚀 Hướng dẫn cài đặt & Khởi chạy

### 1. Cấu hình `.env`

Tạo file `.env` dựa trên `.env.example`:

```ini
STUDENT_ID=msv
PASSWORD=mat_khau_cua_ban
TELEGRAM_BOT_TOKEN=123456789:AAH...
TELEGRAM_CHAT_ID=your_chat_id
CRON_SECRET=your_secret_key_here
```

### 2. Khởi chạy Bot Polling (Máy tính cá nhân / VPS)

```powershell
.\.venv\Scripts\Activate.ps1
python telegram_bot.py
```

### 3. Triển khai Serverless & Vercel Cron (Tự động 100%)

1. **Deploy lên Vercel**:
   - Push mã nguồn lên GitHub (Private repo).
   - Truy cập [vercel.com](https://vercel.com) -> **Add New Project** -> Chọn repo.
   - Thêm các Environment Variables: `STUDENT_ID`, `PASSWORD`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`, `CRON_SECRET` *(tùy chọn)*.
   - Bấm **Deploy**.
2. **Kích hoạt Telegram Webhook**:
   - Truy cập: `https://your-bot-domain.vercel.app/api/set-webhook?url=https://your-bot-domain.vercel.app`
3. **Tự động gửi thông báo mỗi sáng**:
   - File `vercel.json` đã được cấu hình sẵn Vercel Cron để tự động gọi `/api/cron?mode=full` vào lúc **06:30 sáng** (giờ Việt Nam).

---

## ⚡ Các lệnh gửi nhanh 1 lần (Cho Task Scheduler / Cron)

```powershell
python telegram_bot.py --send-today    # Gửi lịch hôm nay
python telegram_bot.py --send-week     # Gửi lịch tuần
python telegram_bot.py --send-exam     # Gửi lịch thi
python telegram_bot.py --send-grades   # Gửi bảng điểm
python telegram_bot.py --send-conduct  # Gửi điểm rèn luyện
python telegram_bot.py --send-messages # Gửi tin nhắn đến
python telegram_bot.py --send-news     # Gửi thông báo trường
python telegram_bot.py --send-courses  # Gửi danh sách học phần
```

---

## ⏰ Tùy chỉnh khung giờ tiết học (`periods.json`)

Bạn có thể dễ dàng chỉnh sửa giờ bắt đầu và kết thúc của từng tiết học bất kỳ lúc nào trong file `periods.json`:

```json
{
  "1": { "start": "07:00", "end": "07:50", "session": "Sáng" },
  "2": { "start": "07:55", "end": "08:45", "session": "Sáng" },
  "3": { "start": "08:50", "end": "09:40", "session": "Sáng" },
  "4": { "start": "09:50", "end": "10:40", "session": "Sáng" },
  "5": { "start": "10:45", "end": "11:35", "session": "Sáng" },
  "6": { "start": "13:00", "end": "13:50", "session": "Chiều" },
  "7": { "start": "13:55", "end": "14:45", "session": "Chiều" },
  "8": { "start": "14:50", "end": "15:40", "session": "Chiều" },
  "9": { "start": "15:50", "end": "16:40", "session": "Chiều" },
  "10": { "start": "16:45", "end": "17:35", "session": "Chiều" },
  "11": { "start": "18:00", "end": "18:50", "session": "Tối" },
  "12": { "start": "18:55", "end": "19:45", "session": "Tối" },
  "13": { "start": "19:50", "end": "20:40", "session": "Tối" }
}
```

Bot sẽ tự động tính toán khoảng thời gian từ tiết đầu đến tiết cuối (ví dụ: `Tiết 2 - 4` ➔ `07:55 - 10:40`).
