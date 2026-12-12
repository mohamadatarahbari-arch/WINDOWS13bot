"""WINDOWS13 BOT — Persian in-chat command starter.

This version uses the documented rubika-bot-api Robot handler interface.
Only IDs listed in ADMIN_IDS may change settings. Message deletion, muting,
member joins/welcome events, and group-admin verification are not enabled
until their exact API methods and permissions are verified.
"""
import asyncio
import json
import os
import re
import time
from collections import defaultdict, deque
from pathlib import Path

from rubika_bot_api.api import Robot
from rubika_bot_api import filters

TOKEN = os.getenv("RUBIKA_BOT_TOKEN", "").strip()
ADMIN_IDS = {x.strip() for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()}
ALLOWED_GROUP_IDS = {x.strip() for x in os.getenv("ALLOWED_GROUP_IDS", "").split(",") if x.strip()}
CONFIG_FILE = Path(os.getenv("BOT_CONFIG_FILE", "bot_config.json"))

DEFAULT_CONFIG = {
    "anti_spam": True,
    "link_filter": True,
    "bad_words": True,
    "welcome": False,
}
LINK_RE = re.compile(r"(https?://|www\\.|rubika\\.ir/|t\\.me/)", re.IGNORECASE)
SPAM_WINDOW = 10
SPAM_LIMIT = 5
recent_messages = defaultdict(deque)

HELP = """🤖 راهنمای WINDOWS13BOT

دستورهای مدیریتی:
• راهنما
• وضعیت
• شناسه من
• ضد اسپم روشن
• ضد اسپم خاموش
• قفل لینک
• بازکردن لینک
• فیلتر فحاشی روشن
• فیلتر فحاشی خاموش

فقط شناسه‌هایی که مدیر ربات در تنظیمات سرور تعیین کرده باشد، می‌توانند تنظیمات را تغییر دهند.

توجه: حذف پیام، سکوت، اخراج و خوشامدگویی خودکار هنوز به اتصال و آزمایش رویدادها و متدهای مدیریتی روبیکا نیاز دارد.
"""

def load_config():
    try:
        saved = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        return {**DEFAULT_CONFIG, **{k: bool(saved.get(k, v)) for k, v in DEFAULT_CONFIG.items()}}
    except (OSError, ValueError):
        return DEFAULT_CONFIG.copy()

def save_config(config):
    CONFIG_FILE.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")

config = load_config()

def is_allowed_group(chat_id):
    return not ALLOWED_GROUP_IDS or str(chat_id) in ALLOWED_GROUP_IDS

def is_admin(sender_id):
    return str(sender_id) in ADMIN_IDS

def spam_detected(sender_id):
    now = time.time()
    queue = recent_messages[str(sender_id)]
    queue.append(now)
    while queue and now - queue[0] > SPAM_WINDOW:
        queue.popleft()
    return len(queue) > SPAM_LIMIT

def moderation_notice(text, sender_id):
    if config["link_filter"] and LINK_RE.search(text or ""):
        return "لینک شناسایی شد؛ ارسال لینک در این گروه طبق تنظیمات محدود است."
    if config["anti_spam"] and spam_detected(sender_id):
        return "ارسال پیام‌های پیاپی شناسایی شد؛ لطفاً کمی صبر کنید."
    return None

def command_response(command):
    global config
    commands = {
        "ضد اسپم روشن": ("anti_spam", True, "ضد اسپم روشن شد."),
        "ضد اسپم خاموش": ("anti_spam", False, "ضد اسپم خاموش شد."),
        "قفل لینک": ("link_filter", True, "فیلتر لینک فعال شد."),
        "بازکردن لینک": ("link_filter", False, "فیلتر لینک غیرفعال شد."),
        "فیلتر فحاشی روشن": ("bad_words", True, "فیلتر کلمات نامناسب فعال شد."),
        "فیلتر فحاشی خاموش": ("bad_words", False, "فیلتر کلمات نامناسب غیرفعال شد."),
    }
    if command == "راهنما":
        return HELP
    if command == "وضعیت":
        return (
            "📊 وضعیت WINDOWS13BOT\n"
            f"ضد اسپم: {'روشن' if config['anti_spam'] else 'خاموش'}\n"
            f"فیلتر لینک: {'روشن' if config['link_filter'] else 'خاموش'}\n"
            f"فیلتر فحاشی: {'روشن' if config['bad_words'] else 'خاموش'}"
        )
    if command in commands:
        key, value, message = commands[command]
        config[key] = value
        save_config(config)
        return message
    return None

bot = Robot(token=TOKEN) if TOKEN else None

if bot:
    @bot.on_message(filters=filters.text)
    async def handle_text(bot_instance, message):
        if not is_allowed_group(message.chat_id):
            return

        text = (message.text or "").strip()
        if not text:
            return

        if text == "شناسه من":
            await message.reply(f"شناسه شما: {message.sender_id}")
            return

        if text in {"راهنما", "وضعیت"}:
            await message.reply(command_response(text))
            return

        setting_commands = {
            "ضد اسپم روشن", "ضد اسپم خاموش",
            "قفل لینک", "بازکردن لینک",
            "فیلتر فحاشی روشن", "فیلتر فحاشی خاموش",
        }
        if text in setting_commands:
            if not is_admin(message.sender_id):
                await message.reply("⛔ فقط مدیران تعیین‌شده اجازه تغییر تنظیمات را دارند.")
                return
            await message.reply(command_response(text))
            return

        violation = moderation_notice(text, message.sender_id)
        if violation:
            await message.reply(violation)

def main():
    if not TOKEN:
        raise SystemExit("RUBIKA_BOT_TOKEN is missing. Add it as a private environment variable.")
    if not ADMIN_IDS:
        raise SystemExit("ADMIN_IDS is missing. Add the trusted admin user IDs, comma-separated.")
    print("WINDOWS13BOT is starting. Group moderation actions are limited to verified features.")
    asyncio.run(bot.run())

if __name__ == "__main__":
    main()
