#!/usr/bin/env python3
"""Kiem tra nhanh Web Vuln Lab v2 (blog/shop, 2 che do Vulnerable/Secure).

Tu khoi dong server o cong rieng voi database tam roi tat.
Chay: python tests/smoke_test.py   (Windows: python tests\\smoke_test.py)
"""

import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_PORT = 5055


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def request(path, data=None, cookie=None):
    url = f"http://127.0.0.1:{TEST_PORT}{path}"
    body = urllib.parse.urlencode(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body,
                                 method="POST" if data is not None else "GET")
    if cookie:
        req.add_header("Cookie", cookie)
    try:
        with OPENER.open(req, timeout=5) as resp:
            return resp.status, resp.headers, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read().decode("utf-8", "replace")


def login(username, password, mode="vuln"):
    status, headers, _ = request(
        "/login", {"username": username, "password": password},
        cookie=f"lab_mode={mode}")
    cookie = headers.get("Set-Cookie") or ""
    session = cookie.split(";")[0] if cookie.startswith("session=") else ""
    return status, f"lab_mode={mode}; {session}" if session else f"lab_mode={mode}"


def main():
    tmp_db = os.path.join(tempfile.gettempdir(), "web-vuln-lab-test.db")
    if os.path.exists(tmp_db):
        os.remove(tmp_db)
    code = (
        "import app; app.PORT = %d; app.DB_PATH = %r; app.init_db(); "
        "from http.server import ThreadingHTTPServer; "
        "ThreadingHTTPServer((app.HOST, app.PORT), app.Handler).serve_forever()"
        % (TEST_PORT, tmp_db)
    )
    proc = subprocess.Popen(
        [sys.executable, "-c", code], cwd=BASE_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    checks = []
    try:
        for _ in range(50):
            try:
                status, _, _ = request("/")
                if status == 200:
                    break
            except Exception:
                time.sleep(0.1)

        _, _, body = request("/")
        checks.append(("Trang chu co shop + blog",
                       "Sản phẩm nổi bật" in body and "Bài viết mới" in body))

        payload = "<img src=x onerror=alert(1)>"
        _, _, body = request("/shop?q=" + urllib.parse.quote(payload))
        checks.append(("Reflected XSS o tim kiem (vuln)", payload in body))
        _, _, body = request("/shop?q=" + urllib.parse.quote(payload),
                             cookie="lab_mode=secure")
        checks.append(("Tim kiem da escape (secure)",
                       payload not in body and "&lt;img" in body))

        _, _, body = request("/?name=" + urllib.parse.quote(payload))
        checks.append(("DOM XSS sink innerHTML (vuln)", ".innerHTML" in body))
        _, _, body = request("/?name=" + urllib.parse.quote(payload),
                             cookie="lab_mode=secure")
        checks.append(("DOM sink textContent (secure)", ".textContent" in body))

        status, ha_cookie = login("ha", "ha123")
        checks.append(("Dang nhap thuong ha", status == 302))

        status, sqli_cookie = login("admin'--", "x")
        _, _, body = request("/profile?id=3", cookie=sqli_cookie)
        checks.append(("SQLi dang nhap admin (vuln)",
                       status == 302 and "LAB-ADMIN-KEY-0000" in body))
        status, _ = login("admin'--", "x", mode="secure")
        checks.append(("SQLi bi chan (secure)", status == 401))

        request("/post/comment", {"post_id": "1", "body": payload},
                cookie=ha_cookie)
        _, _, body = request("/post?id=1")
        checks.append(("Stored XSS binh luan (vuln)", payload in body))
        _, _, body = request("/post?id=1", cookie="lab_mode=secure")
        checks.append(("Binh luan da escape (secure)", payload not in body))

        _, _, body = request("/profile?id=3", cookie=ha_cookie)
        checks.append(("IDOR ho so admin (vuln)", "LAB-ADMIN-KEY-0000" in body))
        status, _, _ = request("/profile?id=3",
                               cookie=ha_cookie.replace("lab_mode=vuln",
                                                        "lab_mode=secure"))
        checks.append(("IDOR ho so bi chan 403 (secure)", status == 403))

        _, _, body = request("/order?id=2", cookie=ha_cookie)
        checks.append(("IDOR don hang nguoi khac (vuln)", "Lan Anh" in body))

        _, _, body = request("/admin")
        checks.append(("Broken Access Control /admin (vuln)",
                       "LAB-ADMIN-KEY-0000" in body))
        status, _, _ = request("/admin", cookie="lab_mode=secure")
        checks.append(("/admin bi chan khi chua dang nhap (secure)",
                       status == 403))

        _, _, body = request("/post?id=4")
        checks.append(("Doc bai nhap chua cong bo (vuln)", "NỘI BỘ" in body))
        status, _, _ = request("/post?id=4", cookie="lab_mode=secure")
        checks.append(("Bai nhap bi chan (secure)", status == 403))

        request("/settings/email", {"email": "attacker@example.local"},
                cookie=ha_cookie)
        _, _, body = request("/settings", cookie=ha_cookie)
        checks.append(("CSRF doi email (vuln)",
                       "attacker@example.local" in body))
        _, secure_cookie = login("ha", "ha123", mode="secure")
        status, _, _ = request("/settings/email",
                               {"email": "attacker2@example.local"},
                               cookie=secure_cookie)
        checks.append(("CSRF thieu token bi chan 403 (secure)", status == 403))

        status, headers, _ = request("/go?url=https://example.com")
        checks.append(("Open Redirect (vuln)",
                       status == 302
                       and headers.get("Location") == "https://example.com"))
        status, _, _ = request("/go?url=https://example.com",
                               cookie="lab_mode=secure")
        checks.append(("Open Redirect bi chan (secure)", status == 400))

        _, _, body = request("/download?file=" + urllib.parse.quote("../secret.txt"))
        checks.append(("Path Traversal doc secret.txt (vuln)",
                       "Path Traversal" in body))
        status, _, _ = request("/download?file=" + urllib.parse.quote("../secret.txt"),
                               cookie="lab_mode=secure")
        checks.append(("Path Traversal bi chan (secure)", status == 404))

        _, _, body = request("/debug")
        checks.append(("Information Disclosure /debug (vuln)",
                       "SECRET_KEY" in body))
        status, _, _ = request("/debug", cookie="lab_mode=secure")
        checks.append(("/debug 404 (secure)", status == 404))

        # Luong shop that: them gio -> dat hang -> xem don
        request("/cart/add", {"product_id": "5"}, cookie=ha_cookie)
        status, headers, _ = request(
            "/cart/checkout", {"address": "Dia chi gia de test"},
            cookie=ha_cookie)
        location = headers.get("Location") or ""
        _, _, body = request(location, cookie=ha_cookie)
        checks.append(("Gio hang -> dat hang -> xem don",
                       status == 302 and "Bình giữ nhiệt" in body))
    finally:
        proc.terminate()
        proc.wait(timeout=5)
        if os.path.exists(tmp_db):
            os.remove(tmp_db)

    failed = 0
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        failed += 0 if ok else 1
    print(f"[*] {len(checks) - failed}/{len(checks)} kiem tra dat")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
