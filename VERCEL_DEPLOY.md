# 🚀 Hướng Dẫn Deploy Lên Vercel & Tích Hợp Cron Trigger Hàng Ngày

Giải pháp **Serverless 100% Miễn Phí** trên **Vercel** kết hợp **cron-job.org** (hoặc Vercel Cron) để tự động gọi kiểm tra và gửi thời khóa biểu / tin nhắn về Telegram mỗi ngày.

---

## 📋 TỔNG QUAN KIẾN TRÚC

```
[Công cụ Cron bên ngoài: cron-job.org / GitHub Actions / Vercel Cron]
                           │
                           ▼ (Gọi GET https://your-domain.vercel.app/api/cron lúc 06:30 sáng)
                 [Vercel Serverless Function]
                           │
             ┌─────────────┴─────────────┐
             ▼                           ▼
[Đăng nhập HUSC lấy TKB/Tin nhắn]   [Gửi tin nhắn về Telegram của bạn]
```

---

## 🛠️ BƯỚC 1: Đẩy mã nguồn lên GitHub

1. Tạo một repository mới trên GitHub (chọn **Private** để bảo mật).
2. Khởi tạo git và push code lên GitHub:
   ```bash
   git init
   git add .
   git commit -m "HUSC Telegram Assistant Serverless for Vercel"
   git branch -M main
   git remote add origin https://github.com/<tai_khoan_cua_ban>/husc.git
   git push -u origin main
   ```
   *(Lưu ý: File `.env` chứa mật khẩu đã được bảo vệ trong `.gitignore` nên sẽ không bị lộ lên GitHub).*

---

## 🌐 BƯỚC 2: Deploy lên Vercel

1. Truy cập [vercel.com](https://vercel.com) và đăng nhập bằng tài khoản GitHub.
2. Bấm **Add New...** -> **Project** -> Chọn repository `husc`.
3. Trong phần **Environment Variables**, thêm 4 biến môi trường sau:
   - `USERNAME`: Mã sinh viên của bạn (ví dụ: `23t1080051`)
   - `PASSWORD`: Mật khẩu đăng nhập HUSC của bạn
   - `TELEGRAM_BOT_TOKEN`: Token bot từ @BotFather
   - `TELEGRAM_CHAT_ID`: Chat ID của bạn (ví dụ: `5015338357`)
   - `CRON_SECRET` *(tùy chọn)*: Khóa bí mật nếu muốn bảo vệ link cron (ví dụ: `husc_secret_key_123`)
4. Bấm **Deploy**.
5. Đợi ~30 giây, Vercel sẽ cấp cho bạn một tên miền miễn phí dạng:
   `https://husc-bot-xxx.vercel.app`

---

## 🤖 BƯỚC 3: Cài đặt Telegram Webhook (Để chat & bấm nút trên Telegram)

Sau khi deploy thành công trên Vercel, mở trình duyệt và truy cập vào link:
```
https://husc-bot-xxx.vercel.app/api/set-webhook?url=https://husc-bot-xxx.vercel.app
```
*(Thay `husc-bot-xxx.vercel.app` bằng domain Vercel thực tế của bạn).*

Trình duyệt sẽ hiển thị:
```json
{"ok": true, "result": true, "description": "Webhook was set"}
```
👉 Từ bây giờ, bạn có thể chat và bấm nút trên Telegram bình thường!

---

## ⏰ BƯỚC 4: Cài đặt Công cụ Gọi Tự Động Hàng Ngày

Bạn có thể dùng 1 trong 2 công cụ miễn phí dưới đây:

### Lựa chọn A: Dùng **cron-job.org** (Khuyên dùng - Rất ổn định & Dễ chỉnh giờ)
1. Đăng ký tài khoản miễn phí tại [cron-job.org](https://cron-job.org).
2. Chọn **Create Cronjob**:
   - **Title**: `HUSC Daily Schedule Reminder`
   - **URL**: `https://husc-bot-xxx.vercel.app/api/cron?mode=full`
     *(Nếu có đặt CRON_SECRET thì điền: `https://husc-bot-xxx.vercel.app/api/cron?mode=full&secret=husc_secret_key_123`)*
   - **Schedule**: Chọn **Every day at 06:30** (hoặc giờ bạn muốn nhận lịch học mỗi sáng).
   - **Timezone**: `Asia/Ho_Chi_Minh (UTC+7)`.
3. Bấm **Create**.

---

### Lựa chọn B: Dùng **Vercel Cron** (Tích hợp sẵn)
File [vercel.json](file:///d:/Workspace/Projects/husc/vercel.json) đã được cấu hình sẵn Vercel Cron tự động kích hoạt `/api/cron?mode=full` vào lúc **06:30 sáng hàng ngày** (giờ Việt Nam).

---

## 🧪 BƯỚC 5: Kiểm tra thử nghiệm

Bạn có thể test ngay bất kỳ lúc nào bằng cách mở trình duyệt và truy cập:
- `https://husc-bot-xxx.vercel.app/api/cron?mode=today` (Gửi ngay lịch hôm nay)
- `https://husc-bot-xxx.vercel.app/api/cron?mode=messages` (Quét tin nhắn mới)
- `https://husc-bot-xxx.vercel.app/api/cron?mode=full` (Kiểm tra cả lịch học và tin nhắn)
