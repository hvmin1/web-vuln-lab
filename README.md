# Web Vuln Lab — học lỗi bảo mật web cơ bản

Một trang web **cố ý chứa lỗ hổng** để tự học các lỗi bảo mật web cơ bản,
chạy hoàn toàn ở máy của bạn. Không cần cài thêm thư viện nào.

## ⚠️ Cảnh báo an toàn

- Chỉ chạy ở `127.0.0.1` (localhost). **Tuyệt đối không deploy lên internet,
  không mở port, không đưa lên hosting/Vercel/GitHub Pages.**
- Mọi tài khoản, email, key trong lab đều là **dữ liệu giả**.
- Chỉ dùng kỹ thuật học được trên hệ thống của bạn hoặc nơi bạn được phép
  kiểm thử (lab này, CTF, PortSwigger Web Security Academy...).
- Repo này để **public** cho mục đích học tập: ai cũng xem/tải code được,
  nhưng chỉ được chạy ở localhost của chính mình như cảnh báo ở trên.

## Cách chạy

Windows (PowerShell):

```powershell
cd web-vuln-lab
python app.py
```

Linux/macOS:

```bash
cd web-vuln-lab
python3 app.py
```

Rồi mở trình duyệt: <http://127.0.0.1:5000>

Dừng lab: `Ctrl+C` trong terminal.

## Các bài trong lab

| # | Lỗ hổng | Đường dẫn |
|---|---------|-----------|
| 1 | Reflected XSS | `/xss/reflected?q=Ha` |
| 2 | Stored XSS | `/xss/stored` |
| 3 | DOM XSS | `/xss/dom?name=Ha` |
| 4 | SQL Injection | `/sqli` |
| 5 | IDOR | `/idor/profile?id=1` |
| 6 | Broken Access Control | `/admin` |
| 7 | CSRF | `/csrf/change-email` |
| 8 | Open Redirect | `/redirect?url=/` |
| 9 | Path Traversal | `/files?file=welcome.txt` |
| 10 | Information Disclosure | `/debug`, `/.env` |

Kèm 2 trang **bản an toàn** để so sánh cách vá: `/secure/xss`,
`/secure/profile`.

## Cách học

1. Đọc đề và mục tiêu từng bài trong [`docs/BAI-TAP.md`](docs/BAI-TAP.md).
2. Tự thử payload trong trình duyệt, xem source `app.py` để hiểu dữ liệu
   đi từ đâu tới đâu (source → sink).
3. Bí thì mở gợi ý ngay trên trang lab.
4. Làm xong mới xem [`docs/DAP-AN-VA-CACH-VA.md`](docs/DAP-AN-VA-CACH-VA.md)
   để đối chiếu payload và cách vá đúng chuẩn.
5. Thử tự vá một bài trong `app.py`, chạy lại, xác nhận payload cũ không
   còn tác dụng. Đó là cách học chắc nhất.

## Kiểm tra nhanh lab có chạy đúng không

```powershell
python tests\smoke_test.py
```

Test này tự khởi động server ở cổng riêng, kiểm tra các endpoint chính
rồi tắt server.
