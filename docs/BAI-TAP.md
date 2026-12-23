# Bài tập — Web Vuln Lab

Làm theo thứ tự. Mỗi bài ghi lại 3 thứ vào sổ tay của bạn:
**lỗi nằm ở đâu trong code — payload nào chứng minh được — vá thế nào.**
Đáp án ở `DAP-AN-VA-CACH-VA.md`, đừng mở trước khi tự thử.

## 1. Reflected XSS — `/xss/reflected?q=Ha`
Mục tiêu: làm trình duyệt chạy JavaScript từ tham số `q` (hiện `alert(1)`
là đạt). Sau đó thử payload không dùng thẻ `<script>`.

## 2. Stored XSS — `/xss/stored`
Mục tiêu: gửi bình luận chứa JavaScript, tải lại trang vẫn chạy.
Câu hỏi: vì sao Stored XSS nguy hiểm hơn Reflected XSS?

## 3. DOM XSS — `/xss/dom?name=Ha`
Mục tiêu: chạy JavaScript chỉ bằng sửa URL. Mở View Source, chỉ ra
**source** (dữ liệu vào) và **sink** (nơi dữ liệu bị đưa vào DOM) là gì.

## 4. SQL Injection — `/sqli`
Mục tiêu: đăng nhập thành `admin` mà không biết mật khẩu admin
(tài khoản thường để kiểm tra form: `ha / ha123`).
Thử thêm: gửi một dấu `'` duy nhất và đọc thông báo lỗi — lỗi đó
cho bạn biết điều gì về câu SQL phía sau?

## 5. IDOR — `/idor/profile?id=1`
Mục tiêu: bạn là user `id=1`, hãy đọc được ghi chú riêng của admin.
Câu hỏi: server đã kiểm tra gì, và thiếu kiểm tra gì?

## 6. Broken Access Control — `/admin`
Mục tiêu: vào trang admin khi chưa đăng nhập gì cả.
So sánh với bài 5: hai lỗi này giống và khác nhau chỗ nào?

## 7. CSRF — `/csrf/change-email`
Trước hết bấm "Đăng nhập demo (ha)" ở thanh điều hướng.
Mục tiêu: email của `ha` bị đổi thành email của kẻ tấn công mà `ha`
không tự bấm nút đổi (dùng trang giả `/csrf/attacker` trong lab).
Câu hỏi: trình duyệt đã tự gửi kèm thứ gì khiến server tin yêu cầu đó?

## 8. Open Redirect — `/redirect?url=/`
Mục tiêu: tạo một link bắt đầu bằng domain của lab nhưng đưa người dùng
sang một trang bên ngoài. Vì sao lỗi "nhẹ" này vẫn bị lợi dụng để lừa đảo?

## 9. Path Traversal — `/files?file=welcome.txt`
Mục tiêu: đọc file `secret.txt` nằm **ngoài** thư mục `lab_files/`.

## 10. Information Disclosure — `/debug`
Mục tiêu: tìm thông tin nội bộ không nên lộ, gồm cả một file cấu hình
quen thuộc ở thư mục gốc của web.

## Bài tự vá (quan trọng nhất)
Chọn 2 bài bất kỳ, tự sửa `app.py` cho an toàn, chạy lại và chứng minh
payload cũ không còn tác dụng nữa. Gợi ý đối chiếu: `/secure/xss` và
`/secure/profile` là mẫu đã vá sẵn.
