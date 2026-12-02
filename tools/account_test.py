"""Accounts in a real browser against the Cloudflare version.

  npm run dev                     (Cloudflare version on http://127.0.0.1:8790/)
  python tools/account_test.py [out_dir]

Device 1 registers, puts coins in the wallet and saves to the account; device 2 (a fresh phone-sized browser) logs in and gets the
coins back. Also checks the short-password and wrong-password messages, logout, and deletes the test account at the end.
"""
import os
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import smoke_test as st  # noqa: E402  (Chrome path)
from playwright.sync_api import sync_playwright  # noqa: E402

OUT = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent.parent / "out")
os.makedirs(OUT, exist_ok=True)
B = os.environ.get("CATARENA_BASE", "http://127.0.0.1:8790/")
email, pw = f"t{random.randint(1000, 9999)}@example.com", "matkhau123"
bad = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=st.CHROME) if hasattr(st, "CHROME") else p.chromium.launch(channel="chrome")
    errs = []
    # ---- device 1: register, put coins in the wallet, save to the account ----
    a = b.new_context(viewport={"width": 1280, "height": 900}).new_page()
    a.on("pageerror", lambda e: errs.append(str(e)))
    a.goto(B)
    a.wait_for_function("window.CatCustom && !document.getElementById('acctbtn').hidden", timeout=60000)
    a.click("#acctbtn")
    a.click("#acctswap")
    a.screenshot(path=OUT + "/acct_register.png")
    a.fill("#acctname", "Bảo")
    a.fill("#acctemail", email)
    a.fill("#acctpw", "123")
    a.click("#acctgo")
    a.wait_for_timeout(800)
    if "8 ký tự" not in a.inner_text("#accterr"):
        bad.append("short password accepted")
    a.fill("#acctpw", pw)
    a.click("#acctgo")
    a.wait_for_function("document.getElementById('acctbtn').classList.contains('in')", timeout=20000)
    a.wait_for_timeout(1500)
    a.evaluate("localStorage.setItem('catwallet', JSON.stringify({coins: 345, owned: ['aura:fire']}))")
    if a.evaluate("window.CatCustom.run('cloud_save')") is not True:
        bad.append("cloud save failed")
    a.click("#acctbtn")
    a.wait_for_timeout(300)
    a.screenshot(path=OUT + "/acct_in.png")
    a.click("#acctx")
    # ---- device 2: fresh browser, log in, the wallet comes back ----
    d = b.new_context(viewport={"width": 390, "height": 844}).new_page()
    d.on("pageerror", lambda e: errs.append(str(e)))
    d.goto(B)
    d.wait_for_function("window.CatCustom && !document.getElementById('acctbtn').hidden", timeout=60000)
    d.click("#acctbtn")
    d.fill("#acctemail", email)
    d.fill("#acctpw", "sai-mat-khau")
    d.click("#acctgo")
    d.wait_for_timeout(1500)
    if "Sai" not in d.inner_text("#accterr"):
        bad.append("wrong password accepted")
    d.screenshot(path=OUT + "/acct_phone_login.png")
    d.fill("#acctpw", pw)
    d.click("#acctgo")
    d.wait_for_function("window.CatCustom && document.getElementById('acctbtn').classList.contains('in')", timeout=60000)
    d.wait_for_timeout(1500)
    coins = d.evaluate("window.CatCustom.run('get_state').coins")
    if coins != 345:
        bad.append(f"device 2 has {coins} coins, want 345")
    d.evaluate("window.CatCustom.run('logout')")
    d.wait_for_timeout(500)
    if d.evaluate("window.CatCustom.run('account')") is not None:
        bad.append("still signed in after logout")
    if not a.evaluate(f"window.CatCustom.run('delete_account', {{password: '{pw}'}})").get("ok"):
        bad.append("delete failed")
    b.close()
if errs:
    bad.append(f"page errors: {errs}")
print("device 2 coins after login:", coins, "| screenshots in", OUT)
print("RESULT:", "PASS" if not bad else "FAIL " + "; ".join(bad))
sys.exit(1 if bad else 0)
