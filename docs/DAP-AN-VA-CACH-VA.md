# Đáp án và cách vá — Web Vuln Lab

Chỉ mở file này sau khi đã tự thử. Mọi payload dưới đây chỉ dùng trong
lab localhost này (hoặc nơi bạn được phép kiểm thử).

## 1. Reflected XSS
Payload mẫu:

```
/xss/reflected?q=<img src=x onerror=alert(1)>
```

Nguyên nhân: `q` được chèn thẳng vào HTML không escape.
Vá: escape theo ngữ cảnh khi xuất ra HTML, ví dụ `html.escape(q)` —
xem mẫu `/secure/xss`. Thêm CSP là lớp phòng thủ phụ, không thay escape.

## 2. Stored XSS
Payload mẫu: gửi bình luận `<img src=x onerror=alert(document.domain)>`.
Nguyên nhân: bình luận lưu nguyên văn rồi hiển thị không escape cho mọi
người xem — nên nguy hiểm hơn Reflected (nạn nhân không cần bấm link lạ).
Vá: escape khi hiển thị (và cân nhắc lọc khi lưu), không tin dữ liệu
người dùng dù đã lưu trong DB.

## 3. DOM XSS
Payload mẫu:

```
/xss/dom?name=<img src=x onerror=alert(1)>
```

Source: `location.search` qua `URLSearchParams`. Sink: `innerHTML`.
Vá: dùng `textContent` thay cho `innerHTML` khi chỉ cần hiển thị text;
nếu bắt buộc chèn HTML thì phải sanitize bằng thư viện uy tín (DOMPurify).

## 4. SQL Injection
Payload mẫu ở ô username, password nhập gì cũng được:

```
admin'--
```

hoặc:

```
' OR 1=1--
```

Nguyên nhân: nối chuỗi trực tiếp vào SQL:
`WHERE username = '{username}' AND password = '{password}'`.
Vá: **parameterized query** — dữ liệu không bao giờ thành một phần của
câu lệnh SQL:

```python
row = conn.execute(
    "SELECT id, username, role FROM users WHERE username = ? AND password = ?",
    (username, password),
).fetchone()
```

Ngoài ra: không hiện lỗi SQL/query ra ngoài cho người dùng, mật khẩu
thật phải hash (bcrypt/argon2) chứ không lưu plain text như lab giả này.

## 5. IDOR
Đổi `id=1` thành `id=3` là đọc được profile admin.
Nguyên nhân: server chỉ lấy theo `id`, không kiểm tra người đang đăng
nhập có quyền xem profile đó không.
Vá: kiểm tra quyền ở server cho **mỗi** yêu cầu (chủ sở hữu hoặc role
đủ quyền), xem mẫu `/secure/profile`. Đổi id thành UUID khó đoán chỉ là
lớp phụ, không thay kiểm tra quyền.

## 6. Broken Access Control
Vào thẳng `/admin` là xem được, server không kiểm tra đăng nhập/role.
Khác IDOR ở chỗ: IDOR là truy cập **đối tượng** của người khác, còn đây
là truy cập **chức năng** dành cho admin.
Vá: mọi route admin phải kiểm tra session + role ở server; ẩn link
trong giao diện không phải là bảo mật.

## 7. CSRF
Đăng nhập demo rồi mở `/csrf/attacker`: form ẩn tự submit, trình duyệt
tự gửi kèm cookie `session`, server chỉ dựa vào cookie nên đổi email.
Vá: CSRF token ngẫu nhiên gắn với session, kiểm tra ở server cho mọi
request thay đổi trạng thái; đặt cookie `SameSite=Lax` (hoặc `Strict`)
và kiểm tra `Origin`/`Referer` là lớp bổ sung.

## 8. Open Redirect
Ví dụ:

```
/redirect?url=https://example.com&go=1
```

Nguyên nhân: redirect tới bất kỳ URL nào được truyền vào — kẻ lừa đảo
dùng domain thật để tạo niềm tin rồi đưa nạn nhân sang trang giả.
Vá: chỉ cho redirect tới đường dẫn nội bộ (allowlist), hoặc map mã
chuyển hướng sang URL cố định ở server.

## 9. Path Traversal
Payload mẫu:

```
/files?file=../secret.txt
```

Nguyên nhân: tên file nối thẳng vào đường dẫn, `../` đi lên thư mục cha.
Vá: chuẩn hoá đường dẫn rồi kiểm tra file đích vẫn nằm trong thư mục
được phép; tốt hơn nữa là allowlist tên file / dùng id thay vì tên file.

## 10. Information Disclosure
`/debug` lộ cấu hình, `/.env` lộ "mật khẩu/key" (đều là dữ liệu giả
trong lab). Ngoài đời thật, đây là cách lộ credential thật.
Vá: tắt debug ở production, không đặt `.env`/file cấu hình trong thư
mục web công khai, chặn truy cập file nhạy cảm ở web server, không hiện
lỗi chi tiết cho người dùng.

## Nguyên tắc chung rút ra
1. **Không tin dữ liệu người dùng** — escape khi xuất, parameterize khi
   vào SQL, validate theo allowlist.
2. **Kiểm tra quyền ở server, mọi lần** — giao diện ẩn nút không có nghĩa gì.
3. **Ít thông tin lộ ra càng tốt** — lỗi chung chung, tắt debug, giấu cấu hình.
4. **Phòng thủ nhiều lớp** — CSP, SameSite, HttpOnly hỗ trợ, nhưng không
   thay được việc vá đúng gốc lỗi.
