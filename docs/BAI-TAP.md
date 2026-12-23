# Bài tập — MinhHa Store & Blog (Web Vuln Lab v2)

Cách làm mỗi bài: làm ở chế độ **VULNERABLE** trước, ghi lại
**lỗi nằm ở đâu — payload nào chứng minh được — vá thế nào**,
rồi gạt sang **SECURE** thử lại cùng payload.
Đáp án ở `DAP-AN-VA-CACH-VA.md`, đừng mở trước khi tự thử.

Tài khoản mẫu: `ha/ha123` (user), `author/author123` (author),
`admin/admin123` (admin).

## 1. Reflected XSS — tìm kiếm sản phẩm
Vào Shop, tìm một từ khoá bình thường rồi để ý từ khoá hiện lại ở đâu.
Mục tiêu: làm trình duyệt chạy JavaScript từ ô tìm kiếm.

## 2. Stored XSS — bình luận bài viết
Đăng nhập `ha`, vào một bài blog và bình luận.
Mục tiêu: bình luận chứa JavaScript, người khác mở bài viết là chạy.
Câu hỏi: vì sao Stored XSS nguy hiểm hơn Reflected XSS?

## 3. DOM XSS — lời chào trang chủ
Trang chủ nhận tham số `?name=`. Mở View Source, chỉ ra **source**
(dữ liệu vào) và **sink** (nơi dữ liệu vào DOM), rồi chạy JavaScript
chỉ bằng sửa URL.

## 4. SQL Injection — đăng nhập / tìm kiếm
Mục tiêu: đăng nhập thành `admin` mà không biết mật khẩu admin.
Thử thêm: gửi một dấu `'` ở ô tìm kiếm và đọc thông báo lỗi —
lỗi đó cho bạn biết điều gì về câu SQL phía sau?

## 5. IDOR — hồ sơ và đơn hàng
Đăng nhập `ha`, mở hồ sơ của mình và một đơn hàng của mình.
Mục tiêu: đọc hồ sơ (gồm ghi chú riêng, API key) và đơn hàng
của người khác chỉ bằng sửa tham số trên URL.

## 6. Broken Access Control — Admin và bài nháp
Mục tiêu 1: vào trang `/admin` khi chưa đăng nhập.
Mục tiêu 2: đọc bài viết nháp chưa công bố (gợi ý: các bài đã đăng
có id 1–3, thử id tiếp theo).
Câu hỏi: hai lỗi này khác IDOR ở chỗ nào?

## 7. CSRF — đổi email
Đăng nhập `ha`, vào Cài đặt xem email hiện tại, rồi mở trang giả mạo
trong lab `/lab/csrf-attacker`.
Mục tiêu: email bị đổi mà bạn không tự bấm nút đổi.
Câu hỏi: trình duyệt đã tự gửi kèm thứ gì khiến server tin yêu cầu đó?
Sau đó gạt SECURE và làm lại: vì sao lần này bị chặn?

## 8. Open Redirect — link ưu đãi
Trang chủ có link ưu đãi qua `/go?url=...`.
Mục tiêu: tạo link bắt đầu bằng domain của shop nhưng đưa người dùng
sang một trang bên ngoài. Vì sao lỗi "nhẹ" này vẫn bị lợi dụng lừa đảo?

## 9. Path Traversal — tải tài liệu
Mục Tài liệu tải file từ thư mục `lab_files/`.
Mục tiêu: đọc file `secret.txt` nằm **ngoài** thư mục đó.

## 10. Information Disclosure
Mục tiêu: tìm thông tin nội bộ không nên lộ, gồm một trang debug
và một file cấu hình quen thuộc ở gốc web.

## Bài tự vá (quan trọng nhất)
Chọn 2 bài, tự sửa nhánh VULNERABLE trong `app.py` cho an toàn
(không nhìn nhánh SECURE), chạy lại và chứng minh payload cũ hết tác dụng.
Sau đó so sánh cách vá của bạn với nhánh SECURE và đáp án.
