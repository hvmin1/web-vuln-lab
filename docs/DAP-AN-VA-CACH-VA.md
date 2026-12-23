# Đáp án và cách vá — MinhHa Store & Blog

Chỉ mở sau khi đã tự thử. Mọi payload dưới đây chỉ dùng trong lab
localhost này (hoặc nơi bạn được phép kiểm thử). Cách vá tương ứng
chính là nhánh **SECURE** trong `app.py` — gạt công tắc ở đầu trang
để kiểm chứng.

## 1. Reflected XSS — tìm kiếm
Payload mẫu ở ô tìm kiếm Shop:

```
/shop?q=<img src=x onerror=alert(1)>
```

Nguyên nhân: từ khoá được chèn thẳng vào HTML không escape.
Vá: escape theo ngữ cảnh khi xuất ra HTML (`html.escape()`),
thêm CSP là lớp phòng thủ phụ, không thay escape.

## 2. Stored XSS — bình luận
Payload mẫu: bình luận `<img src=x onerror=alert(document.domain)>`.
Nguyên nhân: bình luận lưu nguyên văn rồi hiển thị không escape cho
mọi người đọc — nguy hiểm hơn Reflected vì nạn nhân không cần bấm link lạ.
Vá: escape khi hiển thị, không tin dữ liệu người dùng dù đã lưu trong DB.

## 3. DOM XSS — lời chào trang chủ
Payload mẫu:

```
/?name=<img src=x onerror=alert(1)>
```

Source: `location.search` qua `URLSearchParams`. Sink: `innerHTML`.
Vá: dùng `textContent` khi chỉ hiển thị text; nếu bắt buộc chèn HTML
thì sanitize bằng thư viện uy tín (DOMPurify).

## 4. SQL Injection — đăng nhập
Payload mẫu ở ô username, mật khẩu nhập gì cũng được:

```
admin'--
```

hoặc `' OR 1=1--`. Nguyên nhân: nối chuỗi trực tiếp vào SQL.
Vá: **parameterized query** — dữ liệu không bao giờ thành một phần
của câu lệnh SQL:

```python
user = conn.execute(
    "SELECT * FROM users WHERE username=? AND password=?",
    (username, password)).fetchone()
```

Ngoài ra: không hiện lỗi SQL ra ngoài; mật khẩu thật phải hash
(bcrypt/argon2), không lưu plain text như lab giả này.

## 5. IDOR — hồ sơ / đơn hàng
Đăng nhập `ha` (id=1), đổi `/profile?id=1` thành `id=3` là đọc được
hồ sơ admin; tương tự `/order?id=2`, `id=3` là đơn của người khác.
Nguyên nhân: server chỉ lấy theo `id`, không kiểm tra người đang đăng
nhập có quyền xem đối tượng đó không.
Vá: kiểm tra quyền ở server cho **mỗi** yêu cầu (chủ sở hữu hoặc admin).
Đổi id thành UUID khó đoán chỉ là lớp phụ, không thay kiểm tra quyền.

## 6. Broken Access Control — Admin / bài nháp
Vào thẳng `/admin` là xem được danh sách user + API key, server không
kiểm tra đăng nhập/role. Bài nháp `/post?id=4` cũng đọc được dù chưa
công bố. Khác IDOR: IDOR là truy cập **đối tượng** của người khác,
còn đây là truy cập **chức năng/nội dung** dành cho người có quyền.
Vá: mọi route admin và nội dung nháp phải kiểm tra session + role/
chủ sở hữu ở server; ẩn link trong giao diện không phải là bảo mật.

## 7. CSRF — đổi email
Đăng nhập `ha` rồi mở `/lab/csrf-attacker`: form ẩn tự submit, trình
duyệt tự gửi kèm cookie `session`, server chỉ dựa vào cookie nên đổi
email. Vá: CSRF token ngẫu nhiên gắn với session, kiểm tra ở server
cho mọi request thay đổi trạng thái; cookie `SameSite=Lax` và kiểm tra
`Origin` là lớp bổ sung. Ở chế độ SECURE, form thiếu/sai token bị 403.

## 8. Open Redirect — link ưu đãi
Ví dụ: `/go?url=https://example.com`. Nguyên nhân: redirect tới bất kỳ
URL nào được truyền vào — kẻ lừa đảo dùng domain thật để tạo niềm tin
rồi đưa nạn nhân sang trang giả. Vá: chỉ cho redirect tới đường dẫn
nội bộ (allowlist), hoặc map mã chuyển hướng sang URL cố định ở server.

## 9. Path Traversal — tải tài liệu
Payload mẫu: `/download?file=../secret.txt`.
Nguyên nhân: tên file nối thẳng vào đường dẫn, `../` đi lên thư mục cha.
Vá: chỉ lấy tên file (`os.path.basename`), ép file đích nằm trong thư
mục được phép; tốt hơn nữa là allowlist / dùng id thay vì tên file.

## 10. Information Disclosure
`/debug` lộ cấu hình, `/.env` lộ "mật khẩu/key" (đều là dữ liệu giả
trong lab). Ngoài đời thật đây là cách lộ credential thật.
Vá: tắt debug ở production, không đặt `.env` trong thư mục web công
khai, chặn truy cập file nhạy cảm ở web server, lỗi trả cho người dùng
phải chung chung.

## Nguyên tắc chung rút ra
1. **Không tin dữ liệu người dùng** — escape khi xuất, parameterize khi
   vào SQL, validate theo allowlist.
2. **Kiểm tra quyền ở server, mọi lần** — ẩn nút/link không có nghĩa gì.
3. **Ít thông tin lộ ra càng tốt** — lỗi chung chung, tắt debug, giấu cấu hình.
4. **Phòng thủ nhiều lớp** — CSP, SameSite, HttpOnly, CSRF token hỗ trợ
   nhau, nhưng không thay việc vá đúng gốc lỗi.
