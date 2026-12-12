"""Professional web dashboard shell for WINDOWS13 BOT.

Run with: python panel.py
Set PANEL_PASSWORD and PANEL_SECRET_KEY as private environment variables.
This dashboard is a UI/configuration shell; live Rubika actions require a
verified Rubika update adapter and are intentionally not simulated here.
"""
import json
import os
import secrets
from pathlib import Path
from functools import wraps

from flask import Flask, abort, redirect, render_template_string, request, session, url_for

app = Flask(__name__)
app.secret_key = os.getenv("PANEL_SECRET_KEY", secrets.token_hex(32))
PASSWORD = os.getenv("PANEL_PASSWORD")
CONFIG_PATH = Path(os.getenv("PANEL_CONFIG_PATH", "panel_config.json"))

DEFAULTS = {
    "anti_spam": True,
    "link_review": True,
    "welcome": True,
    "blocked_words": True,
}

PAGE = """
<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>WINDOWS13 BOT | پنل مدیریت</title>
<style>
:root{--bg:#0b1020;--card:#131c30;--line:#26334d;--muted:#93a4bf;--txt:#eef4ff;--blue:#6d8cff;--green:#38d39f}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 85% 0,#1b2b50 0,transparent 35%),var(--bg);color:var(--txt);font-family:Tahoma,Arial,sans-serif}
.wrap{max-width:1180px;margin:auto;padding:28px 20px}.top{display:flex;justify-content:space-between;align-items:center;gap:15px;margin-bottom:28px}
.brand{display:flex;align-items:center;gap:13px}.logo{width:48px;height:48px;border-radius:15px;background:linear-gradient(135deg,#7895ff,#4358bd);display:grid;place-items:center;font-weight:bold;font-size:18px}
h1{font-size:20px;margin:0 0 5px}.sub,.muted{color:var(--muted);font-size:13px}.pill{border:1px solid #285a50;color:#70e2bb;background:#12352f;padding:9px 13px;border-radius:30px;font-size:12px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:15px}.card{background:linear-gradient(145deg,#17233a,#111a2d);border:1px solid var(--line);border-radius:18px;padding:20px;box-shadow:0 14px 40px #0002}
.stat{font-size:27px;font-weight:bold;margin:12px 0 5px}.label{font-size:13px;color:var(--muted)}
.layout{display:grid;grid-template-columns:1.35fr .85fr;gap:16px;margin-top:17px}.section-title{font-size:16px;margin:0 0 17px}
.row{display:flex;justify-content:space-between;align-items:center;padding:14px 0;border-bottom:1px solid var(--line);gap:12px}.row:last-child{border:0}
.switch{accent-color:var(--blue);width:18px;height:18px}.btn{border:0;border-radius:12px;padding:12px 17px;background:var(--blue);color:white;font-weight:bold;cursor:pointer}
input[type=password]{width:100%;padding:14px;border-radius:12px;border:1px solid var(--line);background:#0c1425;color:white;margin:10px 0 15px}
.notice{padding:14px;border-radius:13px;background:#302718;border:1px solid #67502a;color:#f4d28a;font-size:13px;line-height:1.9}
footer{text-align:center;color:var(--muted);font-size:12px;margin:28px}
@media(max-width:800px){.grid{grid-template-columns:repeat(2,1fr)}.layout{grid-template-columns:1fr}}
@media(max-width:450px){.grid{grid-template-columns:1fr}.top{align-items:flex-start;flex-direction:column}}
</style></head><body><main class="wrap">
<header class="top"><div class="brand"><div class="logo">W13</div><div><h1>WINDOWS13 BOT</h1><div class="sub">پنل حرفه‌ای مدیریت ربات روبیکا</div></div></div>
{% if logged %}<div><span class="pill">● پنل فعال</span> <a class="btn" style="text-decoration:none;margin-right:8px" href="/logout">خروج</a></div>{% endif %}</header>
{% if not logged %}
<section class="card" style="max-width:430px;margin:70px auto"><h2>ورود مدیر</h2><p class="muted">برای ورود، رمز پنل را وارد کنید.</p>
<form method="post" action="/login"><input type="hidden" name="csrf" value="{{ csrf }}"><input type="password" name="password" placeholder="رمز عبور پنل" required><button class="btn" style="width:100%">ورود به پنل</button></form>
{% if error %}<p style="color:#ff9292">{{error}}</p>{% endif %}</section>
{% else %}
<section class="grid">
<div class="card"><div class="label">وضعیت پنل</div><div class="stat" style="color:var(--green)">فعال</div><div class="label">وب‌داشبورد آماده استفاده است</div></div>
<div class="card"><div class="label">اتصال روبیکا</div><div class="stat" style="font-size:20px">متصل نشده</div><div class="label">نیازمند تکمیل آداپتر رسمی</div></div>
<div class="card"><div class="label">قوانین حفاظتی</div><div class="stat">{{ enabled }}/4</div><div class="label">قابلیت‌های روشن در تنظیمات</div></div>
<div class="card"><div class="label">نسخه</div><div class="stat">1.0</div><div class="label">WINDOWS13 BOT</div></div>
</section>
<div class="layout"><section class="card"><h2 class="section-title">تنظیمات محافظت گروه</h2>
<form method="post" action="/settings"><input type="hidden" name="csrf" value="{{ csrf }}">
{% for key,label in labels.items() %}<div class="row"><span>{{label}}</span><input class="switch" type="checkbox" name="{{key}}" {% if config[key] %}checked{% endif %}></div>{% endfor %}
<div style="margin-top:18px"><button class="btn">ذخیره تنظیمات</button></div></form></section>
<aside class="card"><h2 class="section-title">وضعیت پروژه</h2><div class="notice">این نسخه، پنل وب و ذخیره تنظیمات را فراهم می‌کند. هنوز پیام‌های واقعی گروه روبیکا به پنل وصل نشده‌اند؛ تا زمان تکمیل و آزمایش آداپتر، هیچ اقدام مدیریتی واقعی انجام نمی‌شود.</div><div class="row"><span class="muted">ذخیره تنظیمات</span><b>محلی روی سرور</b></div><div class="row"><span class="muted">امنیت ورود</span><b>رمز محیطی + نشست</b></div></aside></div>
{% endif %}<footer>WINDOWS13 BOT · پنل مدیریت</footer></main></body></html>
"""

LABELS = {
    "anti_spam": "ضد اسپم",
    "link_review": "بررسی لینک و تبلیغات",
    "welcome": "خوشامدگویی",
    "blocked_words": "فیلتر کلمات مسدود",
}

def load_config():
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        return {**DEFAULTS, **{k: bool(data.get(k, v)) for k, v in DEFAULTS.items()}}
    except (OSError, ValueError):
        return DEFAULTS.copy()

def save_config(config):
    CONFIG_PATH.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(24)
    return session["csrf"]

def check_csrf():
    if not secrets.compare_digest(str(request.form.get("csrf", "")), str(session.get("csrf", ""))):
        abort(400)

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("home"))
        return fn(*args, **kwargs)
    return wrapped

@app.get("/")
def home():
    return render_template_string(PAGE, logged=bool(session.get("admin")), csrf=csrf_token(),
                                  config=load_config(), labels=LABELS,
                                  enabled=sum(load_config().values()), error=None)

@app.post("/login")
def login():
    check_csrf()
    if not PASSWORD:
        abort(503, "Set PANEL_PASSWORD in the hosting environment.")
    if secrets.compare_digest(request.form.get("password", ""), PASSWORD):
        session.clear()
        session["admin"] = True
        return redirect(url_for("home"))
    return render_template_string(PAGE, logged=False, csrf=csrf_token(),
                                  config=load_config(), labels=LABELS,
                                  enabled=0, error="رمز عبور نادرست است."), 401

@app.post("/settings")
@login_required
def settings():
    check_csrf()
    config = {key: key in request.form for key in DEFAULTS}
    save_config(config)
    return redirect(url_for("home"))

@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

if __name__ == "__main__":
    if not PASSWORD:
        raise SystemExit("Set PANEL_PASSWORD before starting the admin panel.")
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8080")), debug=False)
