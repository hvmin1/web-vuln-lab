#!/usr/bin/env python3
"""
Web Vuln Lab - trang web CO Y chua lo hong de hoc bao mat web co ban.

CANH BAO:
- Chi chay tren 127.0.0.1 (localhost). Tuyet doi KHONG deploy len internet,
  KHONG mo port, KHONG dung du lieu/tai khoan that trong lab nay.
- Moi du lieu trong lab deu la du lieu gia.
- Chi dung ky thuat hoc duoc o day tren he thong cua ban hoac noi ban
  duoc phep kiem thu (lab, CTF, PortSwigger...).

Chay:  python app.py
Mo:    http://127.0.0.1:5000
Khong can cai them thu vien nao (chi dung Python standard library).
"""

import html
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import SimpleCookie
from urllib.parse import urlparse, parse_qs

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "lab.db")
HOST = "127.0.0.1"  # Co y chi bind localhost, khong bao gio doi thanh 0.0.0.0
PORT = 5000

# Du lieu gia cho cac bai IDOR / Access Control
PROFILES = {
    "1": {"username": "ha", "email": "ha@example.local", "role": "user",
          "note": "Ghi chu rieng cua Ha (gia)"},
    "2": {"username": "wiener", "email": "wiener@example.local", "role": "user",
          "note": "Ghi chu rieng cua wiener (gia)"},
    "3": {"username": "admin", "email": "admin@example.local", "role": "admin",
          "note": "API key gia: LAB-ADMIN-KEY-0000"},
}

# Trang thai trong bo nho (reset khi khoi dong lai server)
COMMENTS = ["Binh luan mau: lab nay hay day!"]
ACCOUNT = {"username": "ha", "email": "ha@example.local"}


def init_db():
    """Tao DB gia cho bai SQL Injection."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DROP TABLE IF EXISTS users")
    conn.execute(
        "CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)"
    )
    conn.executemany(
        "INSERT INTO users VALUES (?, ?, ?, ?)",
        [
            (1, "ha", "ha123", "user"),
            (2, "wiener", "peter", "user"),
            (3, "admin", "mat-khau-admin-gia-khong-doan-duoc", "admin"),
        ],
    )
    conn.commit()
    conn.close()


def page(title, body):
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>{html.escape(title)} - Web Vuln Lab</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 820px; margin: 2rem auto;
         padding: 0 1rem; line-height: 1.6; color: #1a1a1a; }}
  nav a {{ margin-right: .8rem; }}
  .warn {{ background: #fff3cd; border: 1px solid #e0c36a; padding: .7rem 1rem;
           border-radius: 8px; }}
  .box {{ background: #f4f4f5; border: 1px solid #ddd; padding: .7rem 1rem;
          border-radius: 8px; margin: 1rem 0; word-break: break-word; }}
  code {{ background: #eee; padding: .1rem .3rem; border-radius: 4px; }}
  input {{ padding: .4rem; margin: .2rem 0; width: 320px; max-width: 90%; }}
  button {{ padding: .45rem 1rem; cursor: pointer; }}
  details {{ margin: .6rem 0; }}
</style>
</head>
<body>
<nav><a href="/">Trang chu</a><a href="/login-demo">Dang nhap demo (ha)</a></nav>
<h1>{html.escape(title)}</h1>
{body}
<hr>
<p><small>Web Vuln Lab - chi chay o localhost, du lieu gia, de hoc tap.</small></p>
</body>
</html>"""


def lab_intro(objective, hint):
    return f"""
<p><strong>Muc tieu:</strong> {objective}</p>
<details><summary>Goi y (bam de mo)</summary><p>{hint}</p></details>
"""


class Handler(BaseHTTPRequestHandler):
    # ---------- helpers ----------
    def send_html(self, body, status=200, extra_headers=None):
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(data)

    def redirect(self, location, extra_headers=None):
        self.send_response(302)
        self.send_header("Location", location)
        for key, value in (extra_headers or {}).items():
            self.send_header(key, value)
        self.end_headers()

    def read_form(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length).decode("utf-8", "replace")
        return {k: v[0] for k, v in parse_qs(raw).items()}

    def session_user(self):
        cookie = SimpleCookie(self.headers.get("Cookie") or "")
        morsel = cookie.get("session")
        return morsel.value if morsel else None

    def log_message(self, fmt, *args):  # giu terminal gon
        print(f"[*] {self.command} {self.path}")

    # ---------- GET ----------
    def do_GET(self):
        parsed = urlparse(self.path)
        path, qs = parsed.path, parse_qs(parsed.query)
        q = lambda name, default="": qs.get(name, [default])[0]

        if path == "/":
            labs = [
                ("/xss/reflected?q=Ha", "1. Reflected XSS"),
                ("/xss/stored", "2. Stored XSS"),
                ("/xss/dom?name=Ha", "3. DOM XSS"),
                ("/sqli", "4. SQL Injection (dang nhap)"),
                ("/idor/profile?id=1", "5. IDOR"),
                ("/admin", "6. Broken Access Control (trang admin)"),
                ("/csrf/change-email", "7. CSRF (doi email)"),
                ("/redirect?url=/", "8. Open Redirect"),
                ("/files?file=welcome.txt", "9. Path Traversal"),
                ("/debug", "10. Information Disclosure (/debug, /.env)"),
                ("/secure/xss?q=Ha", "Ban an toan de so sanh: XSS da escape"),
                ("/secure/profile?id=1", "Ban an toan de so sanh: profile co kiem tra quyen"),
            ]
            items = "".join(
                f'<li><a href="{html.escape(url)}">{html.escape(name)}</a></li>'
                for url, name in labs
            )
            self.send_html(page("Web Vuln Lab", f"""
<p class="warn"><strong>Canh bao:</strong> trang nay <em>co y</em> chua lo hong
de hoc. Chi chay o <code>127.0.0.1</code>, dung du lieu gia, tuyet doi khong
deploy len internet.</p>
<p>Doc <code>README.md</code> va <code>docs/BAI-TAP.md</code> trong repo,
lam tung bai, roi xem <code>docs/DAP-AN-VA-CACH-VA.md</code> de biet cach va.</p>
<ol>{items}</ol>
"""))

        elif path == "/login-demo":
            # Dang nhap demo: cookie session don gian, co y thieu HttpOnly/SameSite
            self.redirect("/", {"Set-Cookie": "session=ha; Path=/"})
            return

        elif path == "/xss/reflected":
            # LO HONG: q duoc chen thang vao HTML, khong escape.
            self.send_html(page("Reflected XSS", lab_intro(
                "Lam cho trinh duyet chay JavaScript tu tham so <code>q</code>.",
                "Thu chen mot the HTML/JS vao q thay vi text thuong, vi du the img co onerror.",
            ) + f"""
<form><input name="q" value="{q('q')}" placeholder="Nhap ten...">
<button>Tim</button></form>
<div class="box">Ket qua tim kiem cho: {q('q')}</div>
"""))

        elif path == "/xss/stored":
            # LO HONG: binh luan luu lai va hien thi khong escape cho moi nguoi xem.
            comments = "".join(f'<div class="box">{c}</div>' for c in COMMENTS)
            self.send_html(page("Stored XSS", lab_intro(
                "Gui mot binh luan chua JavaScript, tai lai trang van chay.",
                "Cung payload nhu Reflected XSS, nhung gui qua form binh luan.",
            ) + f"""
<form method="post" action="/xss/stored">
<input name="comment" placeholder="Binh luan..."><button>Gui</button></form>
<form method="post" action="/xss/stored/reset"><button>Xoa het binh luan</button></form>
{comments}
"""))

        elif path == "/xss/dom":
            # LO HONG: JavaScript lay du lieu tu URL roi gan vao innerHTML (sink nguy hiem).
            self.send_html(page("DOM XSS", lab_intro(
                "Lam JavaScript chay chi bang cach sua tham so <code>name</code> tren URL.",
                "Xem source trang: du lieu di tu location.search vao innerHTML.",
            ) + """
<div class="box" id="out"></div>
<script>
  const name = new URLSearchParams(location.search).get("name") || "ban";
  // Sink nguy hiem: innerHTML. Cach va: dung textContent.
  document.getElementById("out").innerHTML = "Xin chao, " + name;
</script>
"""))

        elif path == "/sqli":
            self.send_html(page("SQL Injection", lab_intro(
                "Dang nhap duoc vao tai khoan admin ma khong biet mat khau admin.",
                "Cau SQL duoc noi chuoi truc tiep. Thu chen dau nhay don va comment SQL vao o username.",
            ) + """
<form method="post" action="/sqli">
<input name="username" placeholder="Username"><br>
<input name="password" placeholder="Password"><br>
<button>Dang nhap</button></form>
<p>Tai khoan thuong de kiem tra form: <code>ha / ha123</code></p>
"""))

        elif path == "/idor/profile":
            # LO HONG: chi can doi id la xem duoc profile nguoi khac, khong kiem tra quyen.
            profile = PROFILES.get(q("id", "1"))
            if not profile:
                self.send_html(page("IDOR", "<p>Khong tim thay user.</p>"), 404)
                return
            self.send_html(page("IDOR - Profile", lab_intro(
                "Ban la user id=1. Hay xem duoc ghi chu rieng cua admin.",
                "Sua tham so id tren URL thanh 2, roi 3.",
            ) + f"""
<div class="box">
Username: {html.escape(profile['username'])}<br>
Email: {html.escape(profile['email'])}<br>
Role: {html.escape(profile['role'])}<br>
Note: {html.escape(profile['note'])}
</div>
"""))

        elif path == "/admin":
            # LO HONG: trang admin khong kiem tra dang nhap / role gi ca.
            rows = "".join(
                f"<li>{html.escape(p['username'])} ({html.escape(p['role'])}) - "
                f"{html.escape(p['email'])}</li>"
                for p in PROFILES.values()
            )
            self.send_html(page("Admin Panel", lab_intro(
                "Vao duoc trang admin du ban khong phai admin.",
                "Ban vua lam duoc roi: server khong kiem tra gi ca. Day la Broken Access Control.",
            ) + f'<div class="box"><ul>{rows}</ul></div>'))

        elif path == "/csrf/change-email":
            # LO HONG: form doi email khong co CSRF token.
            user = self.session_user()
            if user != "ha":
                self.send_html(page("CSRF", """
<p>Ban chua dang nhap demo. Bam <a href="/login-demo">dang nhap demo (ha)</a>
roi quay lai trang nay.</p>"""))
                return
            self.send_html(page("CSRF - Doi email", lab_intro(
                "Lam email cua ha bi doi ma ha khong tu bam nut doi.",
                "Mo trang /csrf/attacker trong cung trinh duyet sau khi da dang nhap demo.",
            ) + f"""
<div class="box">Tai khoan: ha<br>Email hien tai: {html.escape(ACCOUNT['email'])}</div>
<form method="post" action="/csrf/change-email">
<input name="email" placeholder="Email moi"><button>Doi email</button></form>
<p>Trang gia mao cua ke tan cong (trong lab): <a href="/csrf/attacker">/csrf/attacker</a></p>
"""))

        elif path == "/csrf/attacker":
            # Trang gia: tu dong gui form doi email kem cookie cua nan nhan.
            self.send_html(page("Trang gia mao (lab)", """
<p>Trang nay tu dong gui yeu cau doi email. Quay lai
<a href="/csrf/change-email">/csrf/change-email</a> de xem email da bi doi.</p>
<form id="f" method="post" action="/csrf/change-email">
<input type="hidden" name="email" value="attacker@example.local">
</form>
<script>document.getElementById("f").submit();</script>
"""))

        elif path == "/redirect":
            # LO HONG: redirect toi bat ky URL nao nguoi dung truyen vao.
            target = q("url", "/")
            if q("go") == "1":
                self.redirect(target)
                return
            self.send_html(page("Open Redirect", lab_intro(
                "Tao link tren domain nay nhung dua nguoi dung sang mot trang khac.",
                "Sua tham so url thanh mot dia chi ngoai, them &go=1 de kich hoat.",
            ) + f"""
<p>Link se chuyen toi: <code>{html.escape(target)}</code></p>
<p><a href="/redirect?url={html.escape(target)}&go=1">Bam de chuyen huong</a></p>
"""))

        elif path == "/files":
            # LO HONG: ten file noi thang vao duong dan, khong chan ../
            # (Lab van gioi han trong thu muc du an de khong doc file he thong.)
            filename = q("file", "welcome.txt")
            full = os.path.normpath(os.path.join(BASE_DIR, "lab_files", filename))
            if not full.startswith(BASE_DIR) or not os.path.isfile(full):
                self.send_html(page("Path Traversal", "<p>Khong doc duoc file do.</p>"), 404)
                return
            with open(full, encoding="utf-8", errors="replace") as f:
                content = f.read()
            self.send_html(page("Path Traversal", lab_intro(
                "Doc duoc file secret.txt nam ngoai thu muc lab_files.",
                "Thu dung ../ trong tham so file de di len mot cap thu muc.",
            ) + f'<div class="box"><pre>{html.escape(content)}</pre></div>'))

        elif path == "/debug":
            # LO HONG: lo thong tin noi bo (toan du lieu gia trong lab).
            self.send_html(page("Information Disclosure", lab_intro(
                "Tim thong tin noi bo ma nguoi ngoai khong nen biet.",
                "Thu cac duong dan quen thuoc nhu /debug va /.env",
            ) + """
<div class="box"><pre>
DEBUG = True
DB_HOST = db-noi-bo.example.local
SECRET_KEY = gia-lab-key-0000
ADMIN_EMAIL = admin@example.local
</pre></div>
<p>Thu tiep: <a href="/.env">/.env</a></p>
"""))

        elif path == "/.env":
            body = b"DB_PASSWORD=gia-lab-password-0000\nAPI_KEY=gia-lab-api-key-0000\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif path == "/secure/xss":
            # BAN AN TOAN: escape truoc khi chen vao HTML.
            safe = html.escape(q("q"))
            self.send_html(page("Secure XSS (da va)", f"""
<p>Cung payload nhu bai Reflected XSS se chi hien thanh text o day,
vi server da escape bang <code>html.escape()</code>.</p>
<form><input name="q" placeholder="Nhap thu payload XSS"><button>Tim</button></form>
<div class="box">Ket qua tim kiem cho: {safe}</div>
"""))

        elif path == "/secure/profile":
            # BAN AN TOAN: kiem tra dang nhap va chi cho xem profile cua chinh minh.
            user = self.session_user()
            profile = PROFILES.get(q("id", "1"))
            if user != "ha":
                self.send_html(page("Secure Profile",
                    '<p>Can <a href="/login-demo">dang nhap demo</a> truoc.</p>'), 401)
                return
            if not profile or profile["username"] != user:
                self.send_html(page("Secure Profile",
                    "<p>403 - Ban khong co quyen xem profile nay.</p>"), 403)
                return
            self.send_html(page("Secure Profile", f"""
<p>Chi xem duoc profile cua chinh minh. Thu doi id thanh 3 se bi chan 403.</p>
<div class="box">Username: {html.escape(profile['username'])}<br>
Email: {html.escape(profile['email'])}</div>
"""))

        else:
            self.send_html(page("404", "<p>Khong co trang nay.</p>"), 404)

    # ---------- POST ----------
    def do_POST(self):
        path = urlparse(self.path).path
        form = self.read_form()

        if path == "/xss/stored":
            COMMENTS.append(form.get("comment", ""))  # luu nguyen van: Stored XSS
            self.redirect("/xss/stored")
            return

        if path == "/xss/stored/reset":
            COMMENTS.clear()
            self.redirect("/xss/stored")
            return

        if path == "/sqli":
            username = form.get("username", "")
            password = form.get("password", "")
            # LO HONG: noi chuoi truc tiep vao SQL.
            # Cach va: parameterized query voi dau ? (xem docs/DAP-AN-VA-CACH-VA.md)
            query = (
                "SELECT id, username, role FROM users "
                f"WHERE username = '{username}' AND password = '{password}'"
            )
            conn = sqlite3.connect(DB_PATH)
            try:
                row = conn.execute(query).fetchone()
            except sqlite3.Error as exc:
                row = None
                # LO HONG phu: lo loi SQL ra ngoai (information disclosure)
                self.send_html(page("SQL Injection",
                    f'<div class="box">Loi SQL: {html.escape(str(exc))}<br>'
                    f'Query: <code>{html.escape(query)}</code></div>'
                    '<p><a href="/sqli">Thu lai</a></p>'))
                conn.close()
                return
            conn.close()
            if row:
                self.send_html(page("SQL Injection", f"""
<div class="box">Dang nhap thanh cong!<br>
User: {html.escape(row[1])}<br>Role: {html.escape(row[2])}</div>
<p>Neu role la admin ma ban khong biet mat khau admin, ban da qua bai.</p>
"""))
            else:
                self.send_html(page("SQL Injection",
                    '<p>Sai username/password. <a href="/sqli">Thu lai</a></p>'))

        elif path == "/csrf/change-email":
            # LO HONG: chi dua vao cookie, khong kiem tra CSRF token / Origin.
            if self.session_user() != "ha":
                self.send_html(page("CSRF", "<p>Chua dang nhap demo.</p>"), 401)
                return
            ACCOUNT["email"] = form.get("email", ACCOUNT["email"])
            self.redirect("/csrf/change-email")
            return

        else:
            self.send_html(page("404", "<p>Khong co trang nay.</p>"), 404)


def main():
    init_db()
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"[*] Web Vuln Lab chay tai http://{HOST}:{PORT}")
    print("[*] Chi dung o localhost voi du lieu gia. Ctrl+C de dung.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Da dung lab.")


if __name__ == "__main__":
    main()
