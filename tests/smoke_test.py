#!/usr/bin/env python3
"""Kiem tra nhanh Web Vuln Lab: tu khoi dong server o cong rieng roi tat.

Chay: python tests/smoke_test.py   (Windows: python tests\\smoke_test.py)
"""

import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Cong rieng cho test de khong dung cong 5000 cua lab dang chay
TEST_PORT = 5055


def get(path, cookie=None):
    req = urllib.request.Request(f"http://127.0.0.1:{TEST_PORT}{path}")
    if cookie:
        req.add_header("Cookie", cookie)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def post(path, data, cookie=None):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(
        f"http://127.0.0.1:{TEST_PORT}{path}", data=body, method="POST"
    )
    if cookie:
        req.add_header("Cookie", cookie)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def main():
    # Chay app.py voi PORT ghi de qua bien moi truong khong duoc ho tro,
    # nen test import truc tiep va chay server trong tien trinh con bang -c.
    code = (
        "import app; app.PORT = %d; app.init_db(); "
        "from http.server import ThreadingHTTPServer; "
        "ThreadingHTTPServer((app.HOST, app.PORT), app.Handler).serve_forever()"
        % TEST_PORT
    )
    proc = subprocess.Popen(
        [sys.executable, "-c", code], cwd=BASE_DIR,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    checks = []
    try:
        for _ in range(50):
            try:
                status, _ = get("/")
                if status == 200:
                    break
            except Exception:
                time.sleep(0.1)

        payload = "<img src=x onerror=alert(1)>"
        _, body = get("/xss/reflected?q=" + urllib.parse.quote(payload))
        checks.append(("Reflected XSS phan chieu payload", payload in body))

        _, body = get("/secure/xss?q=" + urllib.parse.quote(payload))
        checks.append(("Secure XSS da escape", payload not in body and "&lt;img" in body))

        _, body = post("/sqli", {"username": "admin'--", "password": "x"})
        checks.append(("SQLi dang nhap admin", "Role: admin" in body))

        _, body = get("/idor/profile?id=3")
        checks.append(("IDOR xem profile admin", "LAB-ADMIN-KEY-0000" in body))

        status, _ = get("/secure/profile?id=3", cookie="session=ha")
        checks.append(("Secure profile chan IDOR (403)", status == 403))

        _, body = get("/admin")
        checks.append(("Broken Access Control /admin", "admin@example.local" in body))

        post("/csrf/change-email", {"email": "attacker@example.local"},
             cookie="session=ha")
        _, body = get("/csrf/change-email", cookie="session=ha")
        checks.append(("CSRF doi email", "attacker@example.local" in body))

        _, body = get("/files?file=" + urllib.parse.quote("../secret.txt"))
        checks.append(("Path Traversal doc secret.txt", "Path Traversal" in body))

        _, body = get("/debug")
        checks.append(("Information Disclosure /debug", "SECRET_KEY" in body))
    finally:
        proc.terminate()
        proc.wait(timeout=5)

    failed = 0
    for name, ok in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}")
        failed += 0 if ok else 1
    print(f"[*] {len(checks) - failed}/{len(checks)} kiem tra dat")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
