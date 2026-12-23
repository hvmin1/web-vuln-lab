# MinhHa Store & Blog — Web Vuln Lab v2

Một website **blog + shop trông thật** (trang chủ, sản phẩm, bài viết,
đăng nhập/đăng ký, bình luận, giỏ hàng, đơn hàng, trang admin) nhưng
**cố ý chứa các lỗ hổng bảo mật web cơ bản nằm ngay trong các luồng thật
của site**, để tự học cách chúng hoạt động và cách vá.

Điểm khác bản cũ: ở đầu trang có công tắc **LAB MODE**:

- **VULNERABLE** — các lỗ hổng đang hoạt động.
- **SECURE** — cùng một luồng (đăng nhập, tìm kiếm, bình luận, đổi email…)
  nhưng đã vá. Gạt qua lại, thử cùng một payload, để thấy rõ khác biệt
  trước/sau khi vá.

## ⚠️ Cảnh báo an toàn

- Chỉ chạy ở `127.0.0.1` (localhost). **Tuyệt đối không deploy lên
  internet, không mở port, không đưa lên hosting/Vercel/GitHub Pages.**
- Mọi tài khoản, email, đơn hàng, key trong lab đều là **dữ liệu giả**.
- Chỉ dùng kỹ thuật học được trên hệ thống của bạn hoặc nơi bạn được phép
  kiểm thử (lab này, CTF, PortSwigger Web Security Academy...).
- Repo này để **public** cho mục đích học tập: ai cũng xem/tải code được,
  nhưng chỉ được chạy ở localhost của chính mình như cảnh báo ở trên.

## Cách chạy

Windows (PowerShell):

```powershell
git clone https://github.com/hvmin1/web-vuln-lab.git
cd web-vuln-lab
python app.py
```

Linux/macOS: thay `python` bằng `python3`. Không cần cài thêm thư viện.

Mở trình duyệt: <http://127.0.0.1:5000> · Dừng lab: `Ctrl+C`.
Muốn reset dữ liệu về ban đầu: dừng server, xoá file `lab.db`, chạy lại.

## Tài khoản mẫu

| Username | Mật khẩu | Vai trò |
|----------|----------|---------|
| `ha` | `ha123` | user |
| `author` | `author123` | author (viết bài) |
| `admin` | `admin123` | admin |

## Các lỗ hổng nằm ở đâu trong site

| # | Lỗ hổng | Luồng thật trong site |
|---|---------|------------------------|
| 1 | Reflected XSS | Tìm kiếm sản phẩm `/shop?q=...` |
| 2 | Stored XSS | Bình luận dưới bài viết `/post?id=1` |
| 3 | DOM XSS | Lời chào trang chủ `/?name=...` |
| 4 | SQL Injection | Form đăng nhập `/login`, tìm kiếm `/shop` |
| 5 | IDOR | Hồ sơ `/profile?id=...`, đơn hàng `/order?id=...` |
| 6 | Broken Access Control | Trang `/admin`, bài nháp `/post?id=4` |
| 7 | CSRF | Đổi email `/settings` |
| 8 | Open Redirect | Link ưu đãi `/go?url=...` |
| 9 | Path Traversal | Tải tài liệu `/download?file=...` |
| 10 | Information Disclosure | `/debug`, `/.env` |

Bản đồ bài tập ngay trong site: <http://127.0.0.1:5000/lab>

## Cách học

1. Đọc đề từng bài trong [`docs/BAI-TAP.md`](docs/BAI-TAP.md).
2. Làm ở chế độ **VULNERABLE**: tự thử payload trong luồng thật
   (tìm kiếm, bình luận, đăng nhập…), xem source `app.py` để hiểu dữ liệu
   đi từ đâu tới đâu (source → sink). Chỗ chứa lỗ hổng đều có comment
   `LO HONG ...` và chỗ đã vá có comment `Ban va ...`.
3. Gạt sang **SECURE**, thử lại đúng payload đó và giải thích vì sao
   nó không còn tác dụng.
4. Đối chiếu đáp án + cách vá chuẩn trong
   [`docs/DAP-AN-VA-CACH-VA.md`](docs/DAP-AN-VA-CACH-VA.md).

## Kiểm tra nhanh

```powershell
python tests\smoke_test.py
```

Test tự khởi động server ở cổng riêng với database tạm, kiểm tra cả hai
chế độ Vulnerable/Secure rồi tắt server.
