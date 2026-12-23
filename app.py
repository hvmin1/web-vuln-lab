#!/usr/bin/env python3
"""
MinhHa Store & Blog.

Website blog du lich ket hop shop do dung hang ngay: trang chu,
san pham, bai viet, dang nhap/dang ky, binh luan, gio hang,
don hang va trang quan tri. Du lieu mau nam trong SQLite.

Chay:  python app.py   ->   http://127.0.0.1:5000
Khong can cai them thu vien (Python standard library).
"""

import html
import os
import secrets
import sqlite3
from datetime import datetime
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "lab.db")
HOST = "127.0.0.1"  # Chi bind localhost, khong bao gio doi thanh 0.0.0.0
PORT = 5000

# session token -> {"user_id": int, "csrf": str, "cart": [product_id,...]}
SESSIONS = {}


# ---------------------------------------------------------------- database
def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT,
            email TEXT, role TEXT, display_name TEXT, note TEXT, api_key TEXT);
        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY, name TEXT, category TEXT, price INTEGER,
            description TEXT, emoji TEXT, gradient TEXT, rating REAL, stock INTEGER);
        CREATE TABLE IF NOT EXISTS posts(
            id INTEGER PRIMARY KEY, author_id INTEGER, title TEXT, excerpt TEXT,
            body TEXT, category TEXT, status TEXT, created_at TEXT, views INTEGER);
        CREATE TABLE IF NOT EXISTS comments(
            id INTEGER PRIMARY KEY, post_id INTEGER, user_id INTEGER,
            body TEXT, created_at TEXT);
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY, user_id INTEGER, product_id INTEGER,
            total INTEGER, status TEXT, address TEXT, created_at TEXT);
        """
    )
    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO users VALUES (?,?,?,?,?,?,?,?)",
            [
                (1, "ha", "ha123", "ha@example.local", "user", "Hà Minh",
                 "Ghi chú riêng của Hà: sắp đi Đà Lạt, nhớ đặt phòng.", "ha-api-key-gia-1111"),
                (2, "author", "author123", "author@example.local", "author", "Lan Anh",
                 "Bản nháp bài viết chưa đăng nằm ở post id=4.", "author-api-key-gia-2222"),
                (3, "admin", "admin123", "admin@example.local", "admin", "Quản trị viên",
                 "Khu vực quản trị, không chia sẻ API key.", "LAB-ADMIN-KEY-0000"),
            ],
        )
        conn.executemany(
            "INSERT INTO products VALUES (?,?,?,?,?,?,?,?,?)",
            [
                (1, "Balo du lịch chống nước 25L", "Du lịch", 649000,
                 "Ngăn laptop 15.6 inch, vải chống nước, quai đeo êm cho chuyến đi dài.",
                 "🎒", "linear-gradient(135deg,#f59e0b,#ef4444)", 4.8, 32),
                (2, "Tai nghe chống ồn chủ động", "Công nghệ", 1890000,
                 "Chống ồn ANC, pin 40 giờ, micro đàm thoại rõ khi đi tàu xe.",
                 "🎧", "linear-gradient(135deg,#6366f1,#06b6d4)", 4.9, 18),
                (3, "Máy ảnh compact du lịch", "Công nghệ", 7490000,
                 "Cảm biến 1 inch, quay 4K, nhỏ gọn bỏ túi áo khoác.",
                 "📷", "linear-gradient(135deg,#0ea5e9,#22c55e)", 4.7, 7),
                (4, "Sổ tay bìa da handmade", "Văn phòng", 249000,
                 "Giấy 100gsm không lem mực, bìa da thật khâu tay.",
                 "📓", "linear-gradient(135deg,#a16207,#facc15)", 4.6, 54),
                (5, "Bình giữ nhiệt 750ml", "Du lịch", 329000,
                 "Giữ lạnh 24 giờ, giữ nóng 12 giờ, thép không gỉ 304.",
                 "🍶", "linear-gradient(135deg,#14b8a6,#84cc16)", 4.8, 41),
                (6, "Bàn phím cơ không dây 75%", "Công nghệ", 1290000,
                 "Switch hot-swap, kết nối 3 thiết bị, keycap PBT.",
                 "⌨️", "linear-gradient(135deg,#8b5cf6,#ec4899)", 4.9, 23),
                (7, "Giày chạy bộ êm nhẹ", "Thể thao", 1590000,
                 "Đế foam đàn hồi, lưới thoáng khí, chỉ 240g mỗi chiếc.",
                 "👟", "linear-gradient(135deg,#f97316,#f43f5e)", 4.7, 29),
                (8, "Đèn bàn học chống mỏi mắt", "Văn phòng", 459000,
                 "Ánh sáng tự nhiên 4000K, 5 mức sáng, cổng sạc USB.",
                 "💡", "linear-gradient(135deg,#eab308,#f97316)", 4.5, 36),
            ],
        )
        conn.executemany(
            "INSERT INTO posts VALUES (?,?,?,?,?,?,?,?,?)",
            [
                (1, 2, "48 giờ ở Đà Lạt: đi đâu, ăn gì?",
                 "Lịch trình 2 ngày gọn nhẹ: chợ Đêm, hồ Xuân Hương và những quán cà phê nhìn ra đồi thông.",
                 "Đà Lạt tháng này se lạnh.\n\nNgày 1: đến nơi buổi sáng, ăn bánh căn, dạo hồ Xuân Hương rồi ghé chợ Đêm.\n\nNgày 2: dậy sớm săn mây, cà phê đồi thông, chiều mua đặc sản rồi về. Bài này có đính kèm ảnh và nhạc ở phần bình luận, bạn đọc nhớ ghé xem.",
                 "Du lịch", "published", "2026-12-18", 1284),
                (2, 2, "Mình chọn balo du lịch thế nào cho chuyến đi 5 ngày?",
                 "Dung tích, ngăn laptop, chống nước: 3 tiêu chí mình ưu tiên và mẫu balo đang dùng.",
                 "Một chiếc balo tốt cứu cả chuyến đi.\n\nMình ưu tiên: dung tích 25L vừa cabin, ngăn laptop riêng, vải chống nước nhẹ.\n\nMẫu mình đang dùng có bán ở mục Shop, ai cần thì xem thử.",
                 "Review", "published", "2026-12-20", 862),
                (3, 1, "Playlist acoustic cho chuyến đi dài",
                 "Danh sách nhạc nhẹ để nghe trên đường, kèm vài file audio mẫu trong Media Library.",
                 "Đi đường dài mà thiếu nhạc thì buồn lắm.\n\nĐây là playlist mình hay nghe: acoustic Việt, indie nhẹ và vài bản piano.\n\nBạn có bài nào hay thì để lại bình luận nhé.",
                 "Âm nhạc", "published", "2026-12-21", 517),
                (4, 2, "[BẢN NHÁP] Kế hoạch ra mắt sản phẩm tháng 1",
                 "Bản nháp nội bộ, chưa công bố.",
                 "NỘI BỘ: tháng 1 ra mắt dòng balo mới, giá dự kiến và nhà cung cấp ghi ở đây. Chưa được công bố ra ngoài.",
                 "Nội bộ", "draft", "2026-12-22", 3),
            ],
        )
        conn.executemany(
            "INSERT INTO comments VALUES (?,?,?,?,?)",
            [
                (1, 1, 1, "Bài viết hay quá, mình cũng sắp đi Đà Lạt!", "2026-12-19 09:12"),
                (2, 1, 2, "Cảm ơn bạn, nhớ mang áo ấm nhé.", "2026-12-19 10:03"),
                (3, 2, 1, "Balo này đựng vừa laptop 16 inch không bạn?", "2026-12-20 21:44"),
            ],
        )
        conn.executemany(
            "INSERT INTO orders VALUES (?,?,?,?,?,?,?)",
            [
                (1, 1, 1, 649000, "Đang giao", "12 Nguyễn Huệ, Quận 1 (địa chỉ giả)", "2026-12-22"),
                (2, 2, 2, 1890000, "Đã giao", "45 Lê Lợi, Đà Nẵng (địa chỉ giả)", "2026-12-15"),
                (3, 3, 3, 7490000, "Đã giao", "Kho nội bộ (địa chỉ giả)", "2026-12-10"),
            ],
        )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------- helpers
def e(value):
    """Escape HTML."""
    return html.escape(str(value if value is not None else ""))


def money(value):
    return f"{int(value):,}".replace(",", ".") + "₫"


CSS = """
*{box-sizing:border-box}body{margin:0;font-family:system-ui,-apple-system,'Segoe UI',sans-serif;
color:#17202a;background:#f6f7f9;line-height:1.6}
a{color:#2563eb;text-decoration:none}a:hover{text-decoration:underline}
header.site{background:#fff;border-bottom:1px solid #e5e7eb;position:sticky;top:0;z-index:10}
.nav{max-width:1120px;margin:auto;display:flex;align-items:center;gap:1.2rem;padding:.8rem 1rem;flex-wrap:wrap}
.logo{font-size:1.35rem;font-weight:800;color:#17202a}.logo span{color:#2563eb}
.nav nav{display:flex;gap:1rem;flex-wrap:wrap}.nav .spacer{flex:1}
.btn{display:inline-block;background:#2563eb;color:#fff!important;border:0;padding:.55rem 1.1rem;
border-radius:10px;cursor:pointer;font-weight:600}.btn:hover{background:#1d4ed8;text-decoration:none}
.btn.ghost{background:#fff;color:#2563eb!important;border:1px solid #2563eb}
.btn.warn{background:#dc2626}.btn.small{padding:.3rem .8rem;font-size:.9rem}
main{max-width:1120px;margin:auto;padding:1.4rem 1rem 3rem}
.hero{background:linear-gradient(120deg,#1e3a8a,#0ea5e9 55%,#22c55e);color:#fff;border-radius:20px;
padding:2.6rem 2rem;margin-bottom:1.6rem}.hero h1{margin:.2rem 0;font-size:2.2rem;line-height:1.2}
.hero p{max-width:640px;opacity:.95}.hero .btn{background:#fff;color:#1d4ed8!important}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:1rem}
.card{background:#fff;border:1px solid #e5e7eb;border-radius:16px;overflow:hidden;
box-shadow:0 1px 3px rgba(0,0,0,.05)}.card .thumb{height:150px;display:flex;align-items:center;
justify-content:center;font-size:4.2rem}.card .body{padding:1rem}.card h3{margin:.2rem 0}
.price{color:#dc2626;font-weight:800;font-size:1.1rem}.muted{color:#6b7280;font-size:.92rem}
.badge{display:inline-block;background:#eef2ff;color:#3730a3;border-radius:999px;
padding:.05rem .6rem;font-size:.8rem;font-weight:600}
.panel{background:#fff;border:1px solid #e5e7eb;border-radius:16px;padding:1.4rem;margin:1rem 0}
input,textarea,select{width:100%;padding:.6rem .8rem;border:1px solid #d1d5db;border-radius:10px;
margin:.3rem 0 .9rem;font:inherit}label{font-weight:600}
.searchbar{display:flex;gap:.6rem}.searchbar input{margin:0}
table{width:100%;border-collapse:collapse}th,td{padding:.55rem .6rem;border-bottom:1px solid #eee;text-align:left}
.comment{border-top:1px solid #eee;padding:.8rem 0}.avatar{display:inline-flex;width:34px;height:34px;
border-radius:50%;background:#2563eb;color:#fff;align-items:center;justify-content:center;font-weight:700}
.alert{padding:.8rem 1rem;border-radius:12px;margin:1rem 0}.alert.err{background:#fef2f2;border:1px solid #fecaca}
.alert.ok{background:#f0fdf4;border:1px solid #bbf7d0}.alert.info{background:#eff6ff;border:1px solid #bfdbfe}
details{margin:.5rem 0}code{background:#eef2f7;padding:.1rem .35rem;border-radius:6px;word-break:break-all}
footer.site{background:#111827;color:#d1d5db;padding:2rem 1rem;margin-top:2rem}
footer .wrap{max-width:1120px;margin:auto;display:flex;gap:2rem;flex-wrap:wrap}
h1.page{margin:.4rem 0 1rem}.post-body{white-space:pre-wrap;font-size:1.05rem}
"""


def layout(handler, title, body):
    user = handler.current_user()
    if user:
        account = (f'<a href="/profile?id={user["id"]}">{e(user["display_name"])}</a>'
                   f'<a href="/orders">Đơn hàng</a><a href="/cart">Giỏ hàng</a>'
                   f'<form method="post" action="/logout" style="display:inline">'
                   f'<button class="btn small ghost">Đăng xuất</button></form>')
    else:
        account = '<a href="/login">Đăng nhập</a><a class="btn small" href="/register">Đăng ký</a>'
    admin_link = '<a href="/admin">Admin</a>' if user and user["role"] == "admin" else ""
    return f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)} · MinhHa Store &amp; Blog</title><style>{CSS}</style></head>
<body>
<header class="site"><div class="nav">
<a class="logo" href="/">MinhHa<span>Store</span> &amp; Blog</a>
<nav><a href="/">Trang chủ</a><a href="/shop">Shop</a><a href="/blog">Blog</a>
<a href="/download?file=welcome.txt">Tài liệu</a>{admin_link}</nav>
<div class="spacer"></div><nav>{account}</nav>
</div></header>
<main>{body}</main>
<footer class="site"><div class="wrap">
<div><strong>MinhHa Store &amp; Blog</strong><br>Blog du lịch + shop đồ dùng hằng ngày.<br>
<span class="muted">© 2026 MinhHa Store &amp; Blog</span></div>
<div><strong>Khám phá</strong><br><a href="/shop">Sản phẩm</a><br><a href="/blog">Bài viết</a><br>
<a href="/download?file=huong-dan.txt">Hướng dẫn mua hàng</a></div>
</div></footer>
</body></html>"""


def product_card(p):
    return f"""<article class="card">
<div class="thumb" style="background:{e(p['gradient'])}">{e(p['emoji'])}</div>
<div class="body"><span class="badge">{e(p['category'])}</span>
<h3><a href="/product?id={p['id']}">{e(p['name'])}</a></h3>
<p class="muted">{e(p['description'])}</p>
<p>⭐ {p['rating']} · Còn {p['stock']} sản phẩm</p>
<p class="price">{money(p['price'])}</p>
<form method="post" action="/cart/add">
<input type="hidden" name="product_id" value="{p['id']}">
<button class="btn small">Thêm vào giỏ</button></form></div></article>"""


def post_card(post):
    return f"""<article class="card"><div class="body">
<span class="badge">{e(post['category'])}</span>
<h3><a href="/post?id={post['id']}">{e(post['title'])}</a></h3>
<p class="muted">{e(post['excerpt'])}</p>
<p class="muted">✍️ {e(post['author_name'])} · {e(post['created_at'])} · 👁 {post['views']}</p>
<a href="/post?id={post['id']}">Đọc tiếp →</a></div></article>"""


class Handler(BaseHTTPRequestHandler):
    # ------------------------------------------------------------ helpers
    def cookies(self):
        jar = SimpleCookie(self.headers.get("Cookie") or "")
        return {k: v.value for k, v in jar.items()}

    def session(self):
        token = self.cookies().get("session")
        return SESSIONS.get(token) if token else None

    def current_user(self):
        sess = self.session()
        if not sess:
            return None
        conn = db()
        user = conn.execute("SELECT * FROM users WHERE id=?",
                            (sess["user_id"],)).fetchone()
        conn.close()
        return user

    def send_html(self, body, status=200, headers=None):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def send_text(self, text, status=200):
        data = text.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location, headers=None):
        self.send_response(302)
        self.send_header("Location", location)
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()

    def page(self, title, body, status=200):
        self.send_html(layout(self, title, body), status)

    def read_form(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8", "replace")
        return {k: v[0] for k, v in parse_qs(raw).items()}

    def start_session(self, user_id):
        token = secrets.token_urlsafe(24)
        SESSIONS[token] = {"user_id": user_id,
                           "cart": []}
        cookie = f"session={token}; Path=/"
        return {"Set-Cookie": cookie}

    def render_user_text(self, text):
        return str(text)

    def log_message(self, fmt, *args):
        print(f"[*] {self.command} {self.path}")

    # ------------------------------------------------------------ GET
    def do_GET(self):
        parsed = urlparse(self.path)
        path, qs = parsed.path, parse_qs(parsed.query)
        q = lambda name, default="": qs.get(name, [default])[0]
        conn = db()
        try:
            if path == "/":
                products = conn.execute(
                    "SELECT * FROM products ORDER BY rating DESC LIMIT 4").fetchall()
                posts = conn.execute(
                    """SELECT p.*, u.display_name author_name FROM posts p
                       JOIN users u ON u.id=p.author_id
                       WHERE p.status='published' ORDER BY p.id DESC LIMIT 3""").fetchall()
                self.page("Trang chủ", f"""
<section class="hero"><span class="badge">Blog du lịch · Shop đồ dùng</span>
<h1>Đi xa hơn, sống gọn hơn.</h1>
<p id="greeting">Chào bạn đến với MinhHa Store &amp; Blog.</p>
<p>Đọc bài viết du lịch, review đồ dùng và mua sắm những món nhỏ mà hữu ích.</p>
<p><a class="btn" href="/shop">Xem sản phẩm</a> <a class="btn" href="/blog">Đọc blog</a></p>
</section>
<script>
  const name = new URLSearchParams(location.search).get("name");
  if (name) document.getElementById("greeting").innerHTML = "Chào " + name + ", chúc bạn một ngày tốt lành!";
</script>
<h2>⭐ Sản phẩm nổi bật</h2>
<div class="grid">{''.join(product_card(p) for p in products)}</div>
<h2 style="margin-top:2rem">✍️ Bài viết mới</h2>
<div class="grid">{''.join(post_card(p) for p in posts)}</div>
<div class="panel"><h3>🎁 Ưu đãi đối tác</h3>
<p>Xem thêm ưu đãi du lịch từ đối tác của shop:</p>
<p><a class="btn ghost" href="/go?url=https://example.com/uu-dai">Đến trang ưu đãi</a></p></div>
""")

            elif path == "/shop":
                query = q("q")
                category = q("category")
                error = ""
                try:
                    rows = conn.execute(
                        "SELECT * FROM products WHERE name LIKE '%" + query +
                        "%' OR category LIKE '%" + query + "%'").fetchall()
                except sqlite3.Error as exc:
                    rows = []
                    error = (f'<div class="alert err">Lỗi SQL: {e(exc)}</div>')
                if category:
                    rows = [r for r in rows if r["category"] == category]
                cats = ["", "Du lịch", "Công nghệ", "Văn phòng", "Thể thao"]
                options = "".join(
                    f'<option value="{e(c)}"{" selected" if c == category else ""}>'
                    f'{e(c or "Tất cả danh mục")}</option>' for c in cats)
                shown_query = self.render_user_text(query)
                self.page("Shop", f"""
<h1 class="page">🛍️ Shop</h1>
<form class="searchbar" method="get" action="/shop">
<input name="q" value="{e(query)}" placeholder="Tìm balo, tai nghe, sổ tay...">
<select name="category" style="width:200px;margin:0">{options}</select>
<button class="btn">Tìm kiếm</button></form>
{error}
<p>Kết quả cho: <strong>{shown_query}</strong> — {len(rows)} sản phẩm</p>
<div class="grid">{''.join(product_card(p) for p in rows) or '<p>Không tìm thấy sản phẩm.</p>'}</div>
""")

            elif path == "/product":
                product = conn.execute("SELECT * FROM products WHERE id=?",
                                       (q("id", "1"),)).fetchone()
                if not product:
                    self.page("404", "<div class='panel'>Không có sản phẩm này.</div>", 404)
                    return
                related = conn.execute(
                    "SELECT * FROM products WHERE category=? AND id<>? LIMIT 3",
                    (product["category"], product["id"])).fetchall()
                self.page(product["name"], f"""
<div class="panel" style="display:flex;gap:1.6rem;flex-wrap:wrap">
<div class="thumb" style="background:{e(product['gradient'])};width:280px;height:240px;
border-radius:16px;display:flex;align-items:center;justify-content:center;font-size:7rem">
{e(product['emoji'])}</div>
<div style="flex:1;min-width:260px"><span class="badge">{e(product['category'])}</span>
<h1 class="page">{e(product['name'])}</h1>
<p>⭐ {product['rating']} · Còn {product['stock']} sản phẩm · Miễn phí giao hàng đơn từ 500.000₫</p>
<p>{e(product['description'])}</p><p class="price" style="font-size:1.6rem">{money(product['price'])}</p>
<form method="post" action="/cart/add">
<input type="hidden" name="product_id" value="{product['id']}">
<button class="btn">🛒 Thêm vào giỏ hàng</button></form></div></div>
<h2>Sản phẩm liên quan</h2>
<div class="grid">{''.join(product_card(p) for p in related)}</div>
""")

            elif path == "/blog":
                posts = conn.execute(
                    """SELECT p.*, u.display_name author_name FROM posts p
                       JOIN users u ON u.id=p.author_id
                       WHERE p.status='published' ORDER BY p.id DESC""").fetchall()
                self.page("Blog", f"""
<h1 class="page">✍️ Blog du lịch &amp; review</h1>
<div class="grid">{''.join(post_card(p) for p in posts)}</div>
""")

            elif path == "/post":
                post = conn.execute(
                    """SELECT p.*, u.display_name author_name FROM posts p
                       JOIN users u ON u.id=p.author_id WHERE p.id=?""",
                    (q("id", "1"),)).fetchone()
                if not post:
                    self.page("404", "<div class='panel'>Không có bài viết này.</div>", 404)
                    return
                user = self.current_user()
                conn.execute("UPDATE posts SET views=views+1 WHERE id=?", (post["id"],))
                conn.commit()
                comments = conn.execute(
                    """SELECT c.*, u.display_name FROM comments c
                       JOIN users u ON u.id=c.user_id
                       WHERE c.post_id=? ORDER BY c.id""", (post["id"],)).fetchall()
                comment_html = "".join(f"""
<div class="comment"><span class="avatar">{e(c['display_name'][:1])}</span>
<strong>{e(c['display_name'])}</strong> <span class="muted">{e(c['created_at'])}</span>
<div>{self.render_user_text(c['body'])}</div></div>""" for c in comments)
                if user:
                    form = f"""
<form method="post" action="/post/comment">
<input type="hidden" name="post_id" value="{post['id']}">
<label>Bình luận với tên {e(user['display_name'])}</label>
<textarea name="body" rows="3" placeholder="Chia sẻ cảm nghĩ của bạn..."></textarea>
<button class="btn">Gửi bình luận</button></form>"""
                else:
                    form = '<p><a href="/login">Đăng nhập</a> để bình luận.</p>'
                draft_note = ('<div class="alert info">Bài viết đang ở trạng thái bản nháp.</div>'
                              if post["status"] == "draft" else "")
                self.page(post["title"], f"""
<article class="panel"><span class="badge">{e(post['category'])}</span>
<h1 class="page">{e(post['title'])}</h1>
<p class="muted">✍️ {e(post['author_name'])} · {e(post['created_at'])} · 👁 {post['views']}</p>
{draft_note}<div class="post-body">{e(post['body'])}</div></article>
<section class="panel"><h2>💬 Bình luận ({len(comments)})</h2>
{comment_html or '<p>Chưa có bình luận nào.</p>'}{form}</section>
""")

            elif path == "/login":
                self.page("Đăng nhập", """
<div class="panel" style="max-width:460px;margin:auto">
<h1 class="page">Đăng nhập</h1>
<form method="post" action="/login">
<label>Tên đăng nhập</label><input name="username" autocomplete="username">
<label>Mật khẩu</label><input name="password" type="password" autocomplete="current-password">
<button class="btn" style="width:100%">Đăng nhập</button></form>
<p>Chưa có tài khoản? <a href="/register">Đăng ký</a></p></div>
""")

            elif path == "/register":
                self.page("Đăng ký", """
<div class="panel" style="max-width:460px;margin:auto">
<h1 class="page">Tạo tài khoản</h1>
<form method="post" action="/register">
<label>Họ tên hiển thị</label><input name="display_name">
<label>Tên đăng nhập</label><input name="username">
<label>Email</label><input name="email" type="email">
<label>Mật khẩu</label><input name="password" type="password">
<button class="btn" style="width:100%">Đăng ký</button></form></div>
""")

            elif path == "/profile":
                user = self.current_user()
                if not user:
                    self.redirect("/login")
                    return
                target_id = q("id", str(user["id"]))
                profile = conn.execute("SELECT * FROM users WHERE id=?",
                                       (target_id,)).fetchone()
                if not profile:
                    self.page("404", "<div class='panel'>Không có người dùng này.</div>", 404)
                    return
                self.page("Hồ sơ", f"""
<div class="panel"><span class="avatar" style="width:56px;height:56px;font-size:1.4rem">
{e(profile['display_name'][:1])}</span>
<h1 class="page">{e(profile['display_name'])}</h1>
<table>
<tr><th>Username</th><td>{e(profile['username'])}</td></tr>
<tr><th>Email</th><td>{e(profile['email'])}</td></tr>
<tr><th>Vai trò</th><td><span class="badge">{e(profile['role'])}</span></td></tr>
<tr><th>Ghi chú riêng</th><td>{e(profile['note'])}</td></tr>
<tr><th>API key</th><td><code>{e(profile['api_key'])}</code></td></tr>
</table>
<p style="margin-top:1rem"><a class="btn ghost" href="/settings">Cài đặt tài khoản</a>
<a class="btn ghost" href="/orders">Đơn hàng của tôi</a></p></div>
""")

            elif path == "/orders":
                user = self.current_user()
                if not user:
                    self.redirect("/login")
                    return
                orders = conn.execute(
                    """SELECT o.*, p.name product_name FROM orders o
                       JOIN products p ON p.id=o.product_id
                       WHERE o.user_id=? ORDER BY o.id DESC""", (user["id"],)).fetchall()
                rows = "".join(
                    f"<tr><td><a href='/order?id={o['id']}'>#{o['id']}</a></td>"
                    f"<td>{e(o['product_name'])}</td><td>{money(o['total'])}</td>"
                    f"<td>{e(o['status'])}</td><td>{e(o['created_at'])}</td></tr>"
                    for o in orders)
                self.page("Đơn hàng", f"""
<h1 class="page">📦 Đơn hàng của tôi</h1>
<div class="panel"><table><tr><th>Mã đơn</th><th>Sản phẩm</th><th>Tổng</th>
<th>Trạng thái</th><th>Ngày</th></tr>{rows or '<tr><td colspan=5>Chưa có đơn nào.</td></tr>'}
</table></div>""")

            elif path == "/order":
                user = self.current_user()
                if not user:
                    self.redirect("/login")
                    return
                order = conn.execute(
                    """SELECT o.*, p.name product_name, u.display_name buyer
                       FROM orders o JOIN products p ON p.id=o.product_id
                       JOIN users u ON u.id=o.user_id WHERE o.id=?""",
                    (q("id", "1"),)).fetchone()
                if not order:
                    self.page("404", "<div class='panel'>Không có đơn hàng này.</div>", 404)
                    return
                self.page(f"Đơn hàng #{order['id']}", f"""
<div class="panel"><h1 class="page">📦 Đơn hàng #{order['id']}</h1>
<table>
<tr><th>Người mua</th><td>{e(order['buyer'])}</td></tr>
<tr><th>Sản phẩm</th><td>{e(order['product_name'])}</td></tr>
<tr><th>Tổng tiền</th><td class="price">{money(order['total'])}</td></tr>
<tr><th>Trạng thái</th><td>{e(order['status'])}</td></tr>
<tr><th>Địa chỉ giao</th><td>{e(order['address'])}</td></tr>
<tr><th>Ngày đặt</th><td>{e(order['created_at'])}</td></tr></table></div>
""")

            elif path == "/cart":
                user = self.current_user()
                if not user:
                    self.redirect("/login")
                    return
                cart = self.session()["cart"]
                items, total = [], 0
                for pid in cart:
                    p = conn.execute("SELECT * FROM products WHERE id=?",
                                     (pid,)).fetchone()
                    if p:
                        items.append(p)
                        total += p["price"]
                rows = "".join(
                    f"<tr><td>{e(p['emoji'])} {e(p['name'])}</td>"
                    f"<td>{money(p['price'])}</td></tr>" for p in items)
                checkout = (f"""
<form method="post" action="/cart/checkout">
<label>Địa chỉ giao hàng</label><input name="address" placeholder="Số nhà, đường, quận...">
<button class="btn">Đặt hàng · {money(total)}</button></form>""" if items else
                            '<p>Giỏ trống. <a href="/shop">Đi mua sắm</a></p>')
                self.page("Giỏ hàng", f"""
<h1 class="page">🛒 Giỏ hàng</h1><div class="panel">
<table>{rows}</table>{checkout}</div>""")

            elif path == "/settings":
                user = self.current_user()
                if not user:
                    self.redirect("/login")
                    return
                self.page("Cài đặt", f"""
<div class="panel" style="max-width:560px;margin:auto">
<h1 class="page">⚙️ Cài đặt tài khoản</h1>
<p>Tài khoản: <strong>{e(user['username'])}</strong></p>
<p>Email hiện tại: <strong>{e(user['email'])}</strong></p>
<form method="post" action="/settings/email">
<label>Email mới</label><input name="email" type="email" placeholder="email-moi@example.com">
<button class="btn">Đổi email</button></form>
</div>
""")

            elif path == "/admin":
                users = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
                orders = conn.execute(
                    """SELECT o.*, u.username FROM orders o
                       JOIN users u ON u.id=o.user_id ORDER BY o.id DESC""").fetchall()
                revenue = sum(o["total"] for o in orders)
                user_rows = "".join(
                    f"<tr><td>{u['id']}</td><td>{e(u['username'])}</td>"
                    f"<td>{e(u['email'])}</td><td>{e(u['role'])}</td>"
                    f"<td><code>{e(u['api_key'])}</code></td></tr>" for u in users)
                order_rows = "".join(
                    f"<tr><td>#{o['id']}</td><td>{e(o['username'])}</td>"
                    f"<td>{money(o['total'])}</td><td>{e(o['status'])}</td></tr>"
                    for o in orders)
                self.page("Admin", f"""
<h1 class="page">🛠️ Quản trị MinhHa Store</h1>
<div class="grid">
<div class="card"><div class="body"><h3>{len(users)}</h3><p class="muted">Người dùng</p></div></div>
<div class="card"><div class="body"><h3>{len(orders)}</h3><p class="muted">Đơn hàng</p></div></div>
<div class="card"><div class="body"><h3>{money(revenue)}</h3><p class="muted">Doanh thu (giả)</p></div></div>
</div>
<div class="panel"><h2>Người dùng</h2><table>
<tr><th>ID</th><th>Username</th><th>Email</th><th>Role</th><th>API key</th></tr>
{user_rows}</table></div>
<div class="panel"><h2>Đơn hàng gần đây</h2><table>
<tr><th>Mã</th><th>Khách</th><th>Tổng</th><th>Trạng thái</th></tr>{order_rows}</table></div>
""")

            elif path == "/go":
                target = q("url", "/")
                self.redirect(target)
                return

            elif path == "/download":
                filename = q("file", "welcome.txt")
                full = os.path.normpath(
                    os.path.join(BASE_DIR, "lab_files", filename))
                if not full.startswith(BASE_DIR):
                    self.page("404", "<div class='panel'>Không đọc được file.</div>", 404)
                    return
                if not os.path.isfile(full):
                    self.page("404", "<div class='panel'>Không có file này.</div>", 404)
                    return
                with open(full, encoding="utf-8", errors="replace") as f:
                    content = f.read()
                self.page("Tài liệu", f"""
<div class="panel"><h1 class="page">📄 Tài liệu: {e(filename)}</h1>
<pre style="white-space:pre-wrap">{e(content)}</pre>
<p class="muted">Tài liệu khác: <a href="/download?file=welcome.txt">welcome.txt</a> ·
<a href="/download?file=huong-dan.txt">huong-dan.txt</a></p></div>
""")

            elif path == "/debug":
                self.page("Debug", """
<div class="panel"><h1 class="page">🐛 Debug info</h1><pre>
DEBUG = True
DB_HOST = db-noi-bo.example.local
SECRET_KEY = gia-lab-key-0000
ADMIN_EMAIL = admin@example.local
</pre></div>
""")

            elif path == "/.env":
                self.send_text("DB_PASSWORD=gia-lab-password-0000\n"
                               "API_KEY=gia-lab-api-key-0000\n")

            else:
                self.page("404", "<div class='panel'><h1>404</h1>"
                          "<p>Không có trang này.</p></div>", 404)
        finally:
            conn.close()




# POST handler duoc gan vao class Handler o cuoi file.
def _do_post(self):
    path = urlparse(self.path).path
    form = self.read_form()
    conn = db()
    try:
        if path == "/login":
            username = form.get("username", "")
            password = form.get("password", "")
            error = ""
            try:
                user = conn.execute(
                    "SELECT * FROM users WHERE username='" + username +
                    "' AND password='" + password + "'").fetchone()
            except sqlite3.Error as exc:
                user = None
                error = f'<div class="alert err">Lỗi SQL: {e(exc)}</div>'
            if user:
                self.redirect(f"/profile?id={user['id']}",
                              self.start_session(user["id"]))
                return
            self.page("Đăng nhập", f"""
<div class="panel" style="max-width:460px;margin:auto">
<h1 class="page">Đăng nhập</h1>{error}
<div class="alert err">Sai tên đăng nhập hoặc mật khẩu.</div>
<form method="post" action="/login">
<label>Tên đăng nhập</label><input name="username" value="{e(username)}">
<label>Mật khẩu</label><input name="password" type="password">
<button class="btn" style="width:100%">Đăng nhập</button></form></div>
""", 401)

        elif path == "/register":
            username = form.get("username", "").strip()
            password = form.get("password", "")
            email = form.get("email", "").strip()
            display = form.get("display_name", "").strip() or username
            if not username or not password:
                self.page("Đăng ký", "<div class='panel'>Thiếu tên đăng nhập/mật khẩu. "
                          "<a href='/register'>Thử lại</a></div>", 400)
                return
            try:
                cur = conn.execute(
                    "INSERT INTO users(username,password,email,role,display_name,note,api_key)"
                    " VALUES (?,?,?,'user',?,'','')",
                    (username, password, email, display))
                conn.commit()
            except sqlite3.IntegrityError:
                self.page("Đăng ký", "<div class='panel'>Tên đăng nhập đã tồn tại. "
                          "<a href='/register'>Thử lại</a></div>", 400)
                return
            self.redirect(f"/profile?id={cur.lastrowid}",
                          self.start_session(cur.lastrowid))
            return

        elif path == "/logout":
            token = self.cookies().get("session")
            SESSIONS.pop(token, None)
            self.redirect("/", {"Set-Cookie": "session=; Path=/; Max-Age=0"})
            return

        elif path == "/post/comment":
            user = self.current_user()
            if not user:
                self.redirect("/login")
                return
            post_id = form.get("post_id", "1")
            conn.execute(
                "INSERT INTO comments(post_id,user_id,body,created_at) VALUES (?,?,?,?)",
                (post_id, user["id"], form.get("body", ""),
                 datetime.now().strftime("%Y-%m-%d %H:%M")))
            conn.commit()
            self.redirect(f"/post?id={post_id}")
            return

        elif path == "/cart/add":
            user = self.current_user()
            if not user:
                self.redirect("/login")
                return
            try:
                pid = int(form.get("product_id", "0"))
            except ValueError:
                pid = 0
            if conn.execute("SELECT id FROM products WHERE id=?",
                            (pid,)).fetchone():
                self.session()["cart"].append(pid)
            self.redirect("/cart")
            return

        elif path == "/cart/checkout":
            user = self.current_user()
            if not user:
                self.redirect("/login")
                return
            cart = self.session()["cart"]
            address = form.get("address", "") or "(chưa nhập địa chỉ)"
            last_order = None
            for pid in cart:
                p = conn.execute("SELECT * FROM products WHERE id=?",
                                 (pid,)).fetchone()
                if p:
                    cur = conn.execute(
                        "INSERT INTO orders(user_id,product_id,total,status,address,created_at)"
                        " VALUES (?,?,?,'Đang xử lý',?,?)",
                        (user["id"], pid, p["price"], address,
                         datetime.now().strftime("%Y-%m-%d")))
                    last_order = cur.lastrowid
            conn.commit()
            self.session()["cart"] = []
            self.redirect(f"/order?id={last_order}" if last_order else "/orders")
            return

        elif path == "/settings/email":
            user = self.current_user()
            if not user:
                self.redirect("/login")
                return
            conn.execute("UPDATE users SET email=? WHERE id=?",
                         (form.get("email", user["email"]), user["id"]))
            conn.commit()
            self.redirect("/settings")
            return

        else:
            self.page("404", "<div class='panel'>Không có trang này.</div>", 404)
    finally:
        conn.close()


Handler.do_POST = _do_post


def main():
    init_db()
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"[*] MinhHa Store & Blog tai http://{HOST}:{PORT}")
    print("[*] Ctrl+C de dung server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("[*] Da dung server.")


if __name__ == "__main__":
    main()
