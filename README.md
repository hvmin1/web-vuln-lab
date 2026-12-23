# MinhHa Store & Blog

Website blog du lịch kết hợp shop đồ dùng hằng ngày, viết bằng Python
thuần (standard library) và SQLite. Không cần cài thêm thư viện.

## Tính năng

- Trang chủ, danh sách sản phẩm, tìm kiếm và lọc theo danh mục
- Chi tiết sản phẩm, giỏ hàng, đặt hàng, xem đơn hàng
- Blog bài viết, bình luận
- Đăng ký, đăng nhập, hồ sơ người dùng, cài đặt tài khoản
- Trang quản trị: người dùng, đơn hàng, doanh thu
- Tải tài liệu hướng dẫn

## Chạy ở máy local

Windows (PowerShell):

```powershell
git clone https://github.com/hvmin1/web-vuln-lab.git
cd web-vuln-lab
python app.py
```

Linux/macOS: thay `python` bằng `python3`.

Mở trình duyệt: <http://127.0.0.1:5000> · Dừng server: `Ctrl+C`.

Dữ liệu mẫu (sản phẩm, bài viết, tài khoản demo) được tạo tự động
lần chạy đầu trong file `lab.db`. Muốn reset dữ liệu: dừng server,
xoá `lab.db`, chạy lại.

## Cấu trúc

```
app.py        Toàn bộ ứng dụng (server, giao diện, dữ liệu mẫu)
lab_files/    Tài liệu tải xuống
secret.txt    File nội bộ của shop
```
