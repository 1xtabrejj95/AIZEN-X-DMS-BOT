import os
import io
import json
import copy
import base64
import secrets
import aiohttp
import asyncio
import time
import html
import traceback
import sys
import re
from datetime import datetime

from pyrogram import Client, filters, enums, idle
from pyrogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from pyrogram.errors import SessionPasswordNeeded, FloodWait, UserNotParticipant, UserAlreadyParticipant
from pyrogram.raw.functions.messages import GetChatInviteImporters, CheckChatInvite
from pyrogram.raw.types import InputUserEmpty
from pyrogram.handlers import MessageHandler, CallbackQueryHandler, ChatJoinRequestHandler

# ================= ENVIRONMENT CONFIG =================
API_ID = int(os.getenv("API_ID") or 30549315)
API_HASH = os.getenv("API_HASH", "4896cd51c0ff53e3c80eb5a1b1d7011b")
BOT_TOKEN = os.getenv("BOT_TOKEN", "9077535495:AAGuVks-8oxkrk-teAGHDK62QTWhd_bFrmM")
ADMINS = [int(x) for x in os.getenv("ADMINS", "8568099330").split(",") if x.strip().isdigit()]

FIRE_EFFECT_ID = "5104841245755180586"
DATA_DIR = os.getenv("DATA_DIR", ".")
os.makedirs(DATA_DIR, exist_ok=True)

bot = Client("AIZENXDMSBOT", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN, in_memory=True)

# ================= 🌟 CUSTOMIZATION HUB (WITH YOUR CUSTOM EMOJI IDs) 🌟 =================
BTN_EMOJIS = {
    "start": "5780773956030043338",   # 🚀
    "user": "6267150926100829360",    # 👨‍🏫 (User/Profile)
    "money": "6030734193594470413",   # 💵
    "diamond": "6030811868078018748", # 💎
    "add": "6032733629719777782",     # ➕
    "cross": "6032606743500951856",   # ❌
    "tick": "6034905633336070030",    # ✅
    "home": "5780385815540535887",    # 🗽
    "shield": "6282846669335702032",  # 🔒
    "setting": "6033129724488715918", # 🧩
    "target": "6030880810893053589",  # 📍
    "globe": "6014898614814382254",   # 🌐
    "stats": "5972211201147408942",   # 📱
    "cal": "6014861794059752708",     # 🗓
    "gift": "5785281906459283269",    # 🎁
    "wait": "6267229004311303657",    # ⌛
    "crown": "5798670723975221399",   # 👑
    "ban": "6032707305865220377",     # 🚫
    "refresh": "6035353718684129368"  # 🔄
}

# ================= IST TIME HELPERS =================
def get_ist(): return time.gmtime(time.time() + 19800)
def get_ist_str(fmt="%Y-%m-%d"): return time.strftime(fmt, get_ist())
def get_ist_ts_str(ts, fmt="%d %b %Y, %I:%M %p"): return time.strftime(fmt, time.gmtime(ts + 19800))

# ================= PREMIUM ANIMATED TEXT EMOJIS =================
def e(eid, fb=""): return f"<tg-emoji emoji-id='{eid}'>{fb}</tg-emoji>"

E_CHK = e("6034905633336070030")   # ✅
E_DIA = e("6030811868078018748")   # 💎
E_SHD = e("6282846669335702032")   # 🔒
E_WRN = e("6267039884016358504")   # ⚠️
E_LNK = e("6267115986541877538")   # ⛓
E_CAL = e("6014861794059752708")   # 🗓
E_MED = e("6266851803103499415")   # 🎖️
E_TRI = e("6035134679647000020")   # 🔺
E_START = e("5780773956030043338") # 🚀
E_PROF = e("6267150926100829360")  # 👨‍🏫
E_ADD = e("6032733629719777782")   # ➕
E_WAIT = e("6267229004311303657")  # ⌛
E_SYNC = e("6035353718684129368")  # 🔄
E_ACT = e("6267107057304868214")   # ⚡️
E_ADM = e("6033129724488715918")   # 🧩
E_STAT = e("5972211201147408942")  # 📱
E_MONEY = e("6030734193594470413") # 💵
E_PREM = e("6266961380604123114")  # ⚜️
E_PLAY = e("6266829404849050968")  # ▶️
E_STOP = e("6267262260243076354")  # 🛑
E_CROSS = e("6032606743500951856") # ❌
E_GLOBE = e("6014898614814382254") # 🌐
E_DOT = e("6032975852990370635")   # 🟢
E_ID = e("6035239240625820254")    # 🆔
E_GIFT = e("5785281906459283269")  # 🎁
E_CROWN = e("5798670723975221399") # 👑

# --- AUTO EMOJI FOR EVERY BUTTON ---
_ICON_FALLBACK = {
    "5780773956030043338": "🚀", "6267150926100829360": "👤", "6030734193594470413": "💵",
    "6030811868078018748": "💎", "6032733629719777782": "➕", "6032606743500951856": "❌",
    "6034905633336070030": "✅", "5780385815540535887": "🏠", "6282846669335702032": "🔒",
    "6033129724488715918": "⚙️", "6030880810893053589": "📍", "6014898614814382254": "🌐",
    "5972211201147408942": "📊", "6014861794059752708": "🗓", "5785281906459283269": "🎁",
    "6267229004311303657": "⌛", "5798670723975221399": "👑", "6032707305865220377": "🚫",
    "6035353718684129368": "🔄",
}
_EMOJI_RULES = [
    (r"back|return|main menu", "🔙"), (r"cancel", "❌"), (r"exit", "🚪"),
    (r"try again", "🔁"), (r"refresh|reset", "🔄"),
    (r"revoke|suspend", "🚫"), (r"reactivate", "✅"),
    (r"clear|wipe|remove|delete|stop", "🗑️"),
    (r"instant|auto[- ]?pay", "⚡"), (r"verification", "🕵️"),
    (r"approve|approval|paid|joined", "✅"), (r"reject", "❌"),
    (r"\bqr\b", "🧾"), (r"upi|manual|payment|gateway|razorpay", "💵"),
    (r"stats|insight|track|click", "📊"), (r"sales|revenue", "💰"), (r"broadcast", "📢"),
    (r"leaderboard", "🏆"), (r"\blog\b", "📋"), (r"free", "🎁"), (r"mandatory", "🔒"),
    (r"join request", "📩"), (r"dialog|\bdms?\b", "💬"), (r"all accounts", "👥"),
    (r"\badd\b|create|clone", "➕"), (r"channel", "📡"),
    (r"photo", "🖼"), (r"preview|\bview\b", "👁"), (r"inspect", "🔍"),
    (r"maintenance", "🛠"), (r"disable", "⛔"), (r"enable", "✅"),
    (r"auto reply|\bai\b|prompt", "🤖"), (r"live|launch|deploy", "🚀"),
    (r"limit", "⚙️"), (r"delay", "⏱"), (r"schedule", "🗓"), (r"bonus|allowance", "🎁"),
    (r"hour|minute", "⏰"), (r"post|content", "📝"), (r"edit", "✏️"),
    (r"grant|vip|premium|plan|pricing|subscription", "💎"),
    (r"all audience", "👥"), (r"active", "🟢"), (r"recent", "🕒"),
    (r"dashboard", "🎛"), (r"account|user|directory", "👤"), (r"\bset\b", "⚙️"),
    (r"scrape", "🧲"), (r"link|url|open", "🔗"),
]

def _auto_emoji(text, icon=None):
    t = str(text or "").strip()
    if not t or ord(t[0]) > 0x2000:
        return text
    low = t.lower()
    for pattern, emo in _EMOJI_RULES:
        if re.search(pattern, low):
            return f"{emo} {t}"
    return f"{_ICON_FALLBACK.get(str(icon), '🔹')} {t}"

# --- RAW API ENGINE FOR COLOR BUTTONS & MESSAGE EFFECTS ---
def ibtn(text, cb=None, url=None, style="primary", icon=None):
    if style not in ["primary", "danger", "success"]:
        style = "primary"
    btn = {"text": _auto_emoji(text, icon), "style": style}
    if cb: btn["callback_data"] = cb
    if url: btn["url"] = url
    return btn

class MockMessage:
    def __init__(self, chat_id, message_id, token=None):
        self.chat = type('Chat', (), {'id': chat_id})()
        self.id = message_id
        self.token = token or BOT_TOKEN

    async def delete(self):
        url = f"https://api.telegram.org/bot{self.token}/deleteMessage"
        async with aiohttp.ClientSession() as session:
            await session.post(url, json={"chat_id": self.chat.id, "message_id": self.id})

async def api_send(chat_id, text, kb=None, photo=None, token=None, client_obj=None, effect_id=None):
    tok = token or BOT_TOKEN
    c_obj = client_obj or bot
    payload = {"chat_id": chat_id, "parse_mode": "HTML"}
    if text and not photo: payload["text"] = text
    elif text and photo: payload["caption"] = text
    if photo: payload["photo"] = photo
    if kb: payload["reply_markup"] = kb

    if effect_id and str(chat_id).isdigit():
        payload["message_effect_id"] = str(effect_id)

    method = "sendPhoto" if photo else "sendMessage"
    url = f"https://api.telegram.org/bot{tok}/{method}"

    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload) as resp:
            data = await resp.json()
            if data.get("ok"):
                return MockMessage(chat_id, data["result"]["message_id"], token=tok)
        if "message_effect_id" in payload:
            payload.pop("message_effect_id", None)
            async with session.post(url, json=payload) as resp2:
                data2 = await resp2.json()
                if data2.get("ok"):
                    return MockMessage(chat_id, data2["result"]["message_id"], token=tok)

    try:
        standard_kb = None
        if kb and "inline_keyboard" in kb:
            pyro_btns = []
            for row in kb["inline_keyboard"]:
                pyro_row = []
                for b in row:
                    pyro_row.append(InlineKeyboardButton(text=b.get("text", ""), callback_data=b.get("callback_data"), url=b.get("url")))
                pyro_btns.append(pyro_row)
            standard_kb = InlineKeyboardMarkup(pyro_btns)

        if photo:
            m = await c_obj.send_photo(chat_id, photo=photo, caption=text, reply_markup=standard_kb, parse_mode=enums.ParseMode.HTML)
        else:
            m = await c_obj.send_message(chat_id, text, reply_markup=standard_kb, parse_mode=enums.ParseMode.HTML)
        return MockMessage(chat_id, m.id, token=tok)
    except Exception:
        return MockMessage(chat_id, None, token=tok)

async def api_edit(chat_id, msg_id, text, kb=None, token=None, client_obj=None):
    tok = token or BOT_TOKEN
    c_obj = client_obj or bot
    payload = {"chat_id": chat_id, "message_id": msg_id, "text": text, "parse_mode": "HTML"}
    if kb: payload["reply_markup"] = kb
    url = f"https://api.telegram.org/bot{tok}/editMessageText"

    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=payload) as resp:
            data = await resp.json()
            if data.get("ok"):
                return MockMessage(chat_id, data["result"]["message_id"], token=tok)

    try:
        standard_kb = None
        if kb and "inline_keyboard" in kb:
            pyro_btns = []
            for row in kb["inline_keyboard"]:
                pyro_row = []
                for b in row:
                    pyro_row.append(InlineKeyboardButton(text=b.get("text", ""), callback_data=b.get("callback_data"), url=b.get("url")))
                pyro_btns.append(pyro_row)
            standard_kb = InlineKeyboardMarkup(pyro_btns)
        m = await c_obj.edit_message_text(chat_id, msg_id, text, reply_markup=standard_kb, parse_mode=enums.ParseMode.HTML)
        return MockMessage(chat_id, m.id, token=tok)
    except Exception:
        return MockMessage(chat_id, msg_id, token=tok)

async def safe_edit(query, text, kb=None, token=None, client_obj=None):
    chat_id = query.message.chat.id
    msg_id = query.message.id
    if query.message.photo or query.message.video or query.message.document:
        await query.message.delete()
        return await api_send(chat_id, text, kb=kb, token=token, client_obj=client_obj)
    else:
        return await api_edit(chat_id, msg_id, text, kb=kb, token=token, client_obj=client_obj)

# ================= IN-MEMORY STORAGE =================
class _AsyncCursor:
    def __init__(self, items):
        self.items = items
    def __aiter__(self):
        self._i = 0
        return self
    async def __anext__(self):
        if self._i >= len(self.items):
            raise StopAsyncIteration
        item = self.items[self._i]
        self._i += 1
        return item
    async def to_list(self, length=None):
        return self.items if length is None else self.items[:length]

class _MemoryCollection:
    def __init__(self, path=None):
        self.data = {}
        self.path = path
        self.dirty = False
        self._load()

    def _load(self):
        if not self.path or not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if isinstance(loaded, dict):
                self.data = loaded
        except Exception as ex:
            print(f"[DB] Could not load {self.path}: {ex}")

    def _write_file(self, payload):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(payload)
        os.replace(tmp, self.path)

    async def flush(self):
        if not self.path or not self.dirty:
            return
        self.dirty = False
        try:
            payload = json.dumps(self.data, ensure_ascii=False, default=str)
            await asyncio.to_thread(self._write_file, payload)
        except Exception as ex:
            self.dirty = True
            print(f"[DB] Save failed for {self.path}: {ex}")

    async def find_one(self, query):
        if query.get("_id") in self.data:
            return dict(self.data[query["_id"]])
        for doc in self.data.values():
            if all(doc.get(k) == v for k, v in query.items()):
                return dict(doc)
        return None

    async def insert_one(self, doc):
        self.data[doc["_id"]] = dict(doc)
        self.dirty = True
        return type("Result", (), {"inserted_id": doc["_id"]})()

    def _set_path(self, doc, path, value):
        parts = path.split(".")
        cur = doc
        for part in parts[:-1]:
            if part not in cur or not isinstance(cur[part], dict):
                cur[part] = {}
            cur = cur[part]
        cur[parts[-1]] = value

    def _get_path(self, doc, path, default=0):
        cur = doc
        for part in path.split("."):
            if not isinstance(cur, dict) or part not in cur:
                return default
            cur = cur[part]
        return cur

    def _match(self, doc, query):
        for key, expected in query.items():
            actual = self._get_path(doc, key, None)
            if isinstance(expected, dict):
                if "$gt" in expected and not (actual is not None and actual > expected["$gt"]): return False
                if "$gte" in expected and not (actual is not None and actual >= expected["$gte"]): return False
                if "$lt" in expected and not (actual is not None and actual < expected["$lt"]): return False
                if "$lte" in expected and not (actual is not None and actual <= expected["$lte"]): return False
            elif actual != expected:
                return False
        return True

    async def update_one(self, query, update, upsert=False):
        doc = None
        key = query.get("_id")
        if key is not None and key in self.data:
            doc = self.data[key]
        else:
            for k, candidate in self.data.items():
                if self._match(candidate, query):
                    key, doc = k, candidate
                    break
        if doc is None:
            if not upsert:
                return type("Result", (), {"matched_count": 0, "modified_count": 0})()
            doc = dict(query)
            key = query.get("_id", str(len(self.data)))
            doc["_id"] = key
            self.data[key] = doc

        for op, fields in update.items():
            for path, value in fields.items():
                if op == "$set":
                    self._set_path(doc, path, value)
                elif op == "$inc":
                    self._set_path(doc, path, self._get_path(doc, path, 0) + value)
                elif op in ("$push", "$addToSet"):
                    arr = self._get_path(doc, path, [])
                    if not isinstance(arr, list): arr = []
                    if op == "$push" or value not in arr:
                        arr.append(value)
                    self._set_path(doc, path, arr)
        self.dirty = True
        return type("Result", (), {"matched_count": 1, "modified_count": 1})()

    async def count_documents(self, query):
        return sum(1 for doc in self.data.values() if self._match(doc, query))

    def find(self, query):
        return _AsyncCursor([dict(d) for d in self.data.values() if self._match(d, query)])

    def aggregate(self, pipeline):
        items = [dict(d) for d in self.data.values()]
        for stage in pipeline:
            if "$match" in stage:
                items = [d for d in items if self._match(d, stage["$match"])]
            elif "$sort" in stage:
                for field, direction in reversed(list(stage["$sort"].items())):
                    items.sort(key=lambda d: self._get_path(d, field, 0), reverse=(direction < 0))
            elif "$limit" in stage:
                items = items[:stage["$limit"]]
        return _AsyncCursor(items)

users_col = _MemoryCollection(os.path.join(DATA_DIR, "data_users.json"))
settings_col = _MemoryCollection(os.path.join(DATA_DIR, "data_settings.json"))
USER_STATES, ACTIVE_TASKS = {}, {}
AUTO_REPLY_CLIENTS = {}
AUTO_REPLY_COOLDOWN = {}
CHILD_BOT_CLIENTS = {}
PENDING_ORDERS = {}

DEFAULT_CONFIG = {
    "_id": "config", "price_1d_inr": "25", "price_3d_inr": "60",
    "price_7d_inr": "120", "price_1m_inr": "350",
    "upi_manual": "not_set", "razorpay_key": "none",
    "global_ai_key": "none", "global_ai_url": "https://api.groq.com/openai/v1/chat/completions", "global_ai_model": "llama-3.1-8b-instant",
    "free_trial_limit": 100, "msg_delay": 0, "log_channel": "none", "success_log_channel": "none", "leaderboard_channel": "none",
    "free_channel_id": "none", "free_channel_link": "none", "total_sales_inr": 0, "global_dms": 0, "sales_history": {},
    "qr_manual": "none", "fsub_channels": [], "start_photo": "none",
    "reqall_id": "none", "reqall_link": "none", "website_link": "not_set", "pending_bot_link": "not_set", "forward_bot_link": "not_set",
    "ldb_time": 21, "free_req_limit": 300, "ref_bonus": 50, "maintenance": False, "promo_codes": {},
    "tracked_links": {}, "child_bots": {}
}

async def init_db():
    cfg = await settings_col.find_one({"_id": "config"})
    if cfg is None:
        await settings_col.insert_one(copy.deepcopy(DEFAULT_CONFIG))
    else:
        missing = {k: copy.deepcopy(v) for k, v in DEFAULT_CONFIG.items() if k not in cfg}
        if missing:
            await settings_col.update_one({"_id": "config"}, {"$set": missing})

async def flush_all():
    for col in (users_col, settings_col):
        try: await col.flush()
        except Exception as ex: print(f"[DB] flush error: {ex}")

async def autosave_task():
    while True:
        await asyncio.sleep(15)
        await flush_all()

# Optional lightweight HTTP server when $PORT is provided by container hosts
async def start_health_server():
    port = os.getenv("PORT")
    if not port:
        return
    try:
        from aiohttp import web
        async def health(request):
            return web.Response(text="Bot is online!")
        app = web.Application()
        app.router.add_get("/", health)
        app.router.add_get("/health", health)
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, "0.0.0.0", int(port))
        await site.start()
        print(f"Health server active on port {port}")
    except Exception as ex:
        print(f"Health server skipped: {ex}")

# ================= HELPER FUNCTIONS =================
async def get_user(user_id):
    user_id = str(user_id)
    today = get_ist_str("%Y-%m-%d")
    user = await users_col.find_one({"_id": user_id})
    if not user:
        user = {
            "_id": user_id, "username": "", "banned": False, "premium_expiry": 0,
            "sessions": [], "saved_channels": [], "scraped_users": [],
            "custom_msg_type": "text", "custom_msg": "HELLO", "custom_caption": "",
            "auto_reply_enabled": False, "auto_reply_mode": "text",
            "auto_reply_text": "Hello! I am currently unavailable. I will reply soon.",
            "ai_prompt": "You are a helpful sales assistant. Reply in short, friendly Hinglish and help the user buy our VIP service.",
            "ai_api_key": "", "ai_model": "llama-3.1-8b-instant",
            "total_dms": 0, "daily_dms": 0, "bonus_dms": 0, "referrals": 0, "referred_by": "",
            "last_date": today, "messaged_users": {}, "pending_chats": []
        }
        await users_col.insert_one(user)
    else:
        if user.get("last_date") != today:
            await users_col.update_one({"_id": user_id}, {"$set": {"daily_dms": 0, "last_date": today}})
            user["daily_dms"] = 0; user["last_date"] = today
    return user

def free_remaining(u, config):
    total = int(config.get("free_trial_limit") or 100) + int(u.get("bonus_dms", 0) or 0)
    return max(0, total - int(u.get("total_dms", 0) or 0)), total

async def is_premium(user_id): return (await get_user(user_id)).get("premium_expiry", 0) > time.time()

# ================= BACKGROUND TASKS =================
async def auto_leaderboard_task():
    while True:
        try:
            config = await settings_col.find_one({"_id": "config"})
            ldb_channel = config.get("leaderboard_channel", "none")
            ldb_time = int(config.get("ldb_time", 21))

            if ldb_channel != "none" and get_ist().tm_hour == ldb_time:
                today = get_ist_str("%Y-%m-%d")
                last_post = config.get("last_ldb_post", "")
                if last_post != today:
                    top_today = await users_col.aggregate([{"$match": {"last_date": today, "daily_dms": {"$gt": 0}}}, {"$sort": {"daily_dms": -1}}, {"$limit": 10}]).to_list(10)
                    if top_today:
                        text = f"{E_MED} <i><b>Daily DM Leaderboard ({today})</b></i> {E_MED}\n\n"
                        for i, u in enumerate(top_today):
                            un = f"(@{u['username']})" if u.get('username') and u['username'] != "N/A" else ""
                            text += f"<i><b>{i+1}.</b> <code>...{str(u['_id'])[-4:]}</code> {un} - {u['daily_dms']} DMs</i>\n"
                        text += f"\n{E_START} <i>Automatically Generated</i>"
                        try:
                            lc_id = int(ldb_channel) if str(ldb_channel).replace("-", "").isdigit() else ldb_channel
                            await api_send(lc_id, text)
                            await settings_col.update_one({"_id": "config"}, {"$set": {"last_ldb_post": today}})
                        except Exception: pass
        except: pass
        await asyncio.sleep(1800)

# ================= FORCE JOIN ENGINE =================
def get_fwd_chat(message):
    fc = getattr(message, "forward_from_chat", None)
    if fc:
        return fc
    origin = getattr(message, "forward_origin", None)
    return getattr(origin, "chat", None) if origin else None

def get_fwd_msg_id(message):
    mid = getattr(message, "forward_from_message_id", None)
    if mid:
        return mid
    origin = getattr(message, "forward_origin", None)
    return getattr(origin, "message_id", None) if origin else None

def get_start_photo(config):
    p = str((config or {}).get("start_photo", "none") or "none").strip()
    return None if p.lower() in ("none", "not_set", "null", "") else p

def _fix_link(link):
    s = str(link or "").strip()
    if not s or s.lower() in ("none", "not_set", "null"):
        return None
    if s.startswith("http"):
        return s
    if s.startswith("@"):
        return f"https://t.me/{s[1:]}"
    if "t.me/" in s:
        return "https://" + s.lstrip("/")
    return f"https://t.me/{s}"

def _chat_ref(chat_id):
    s = str(chat_id).strip()
    if "t.me/" in s and "+" not in s and "joinchat" not in s:
        s = "@" + s.split("t.me/")[-1].split("/")[0].replace("@", "")
    if s.lstrip("-").isdigit():
        return int(s)
    return s

async def handle_join_requests(client, join_request):
    try:
        user_id = str(join_request.from_user.id)
        chat_id = str(join_request.chat.id)
        await get_user(user_id)
        await users_col.update_one({"_id": user_id}, {"$addToSet": {"pending_chats": chat_id}})
    except Exception as ex:
        print(f"[JoinRequest] error: {ex}")

async def _is_member(chat_ref, user_id):
    try:
        m = await bot.get_chat_member(chat_ref, int(user_id))
    except UserNotParticipant:
        return False
    except FloodWait as fw:
        await asyncio.sleep(min(int(fw.value), 5))
        return None
    except Exception as ex:
        print(f"[ForceJoin] cannot verify {chat_ref}: {ex}")
        return None
    st = m.status
    if st in (enums.ChatMemberStatus.OWNER, enums.ChatMemberStatus.ADMINISTRATOR, enums.ChatMemberStatus.MEMBER):
        return True
    if st == enums.ChatMemberStatus.RESTRICTED:
        return bool(getattr(m, "is_member", True))
    return False

async def check_force_join(user_id):
    if int(user_id) in ADMINS:
        return True, []
    config = await settings_col.find_one({"_id": "config"})
    u = await get_user(user_id)
    pending = {str(x) for x in u.get("pending_chats", [])}

    targets = []
    for i, ch in enumerate(config.get("fsub_channels", [])):
        cid = str(ch.get("id", "")).strip()
        if not cid or cid.lower() == "none":
            continue
        targets.append((cid, ch.get("title") or f"Channel {i+1}", ch.get("link", "")))
    reqall_id = str(config.get("reqall_id", "none")).strip()
    if reqall_id.lower() != "none":
        targets.append((reqall_id, "Mandatory Request", config.get("reqall_link", "none")))

    to_check = []
    for cid, title, link in targets:
        bare = cid.replace("-100", "")
        if cid in pending or bare in pending or ("-100" + bare) in pending:
            continue
        to_check.append((cid, title, link))

    results = await asyncio.gather(*[_is_member(_chat_ref(c), user_id) for c, _, _ in to_check]) if to_check else []
    not_joined = [(t, l) for (c, t, l), ok in zip(to_check, results) if ok is False]
    return len(not_joined) == 0, not_joined

def build_fsub_prompt(not_joined_list):
    text = f"{E_WRN} <i><b>Subscription Verification Required!</b>\n\nBot use karne se pehle neeche diye sabhi channels join karo, phir <b>I Have Joined</b> dabao.</i>"
    rows, row = [], []
    for title, link in not_joined_list:
        url = _fix_link(link)
        if not url:
            continue
        row.append(ibtn("📢 " + str(title)[:30], url=url, style="primary"))
        if len(row) == 2:
            rows.append(row); row = []
    if row:
        rows.append(row)
    rows.append([ibtn("I Have Joined", "check_join", style="success", icon=BTN_EMOJIS["tick"])])
    return text, {"inline_keyboard": rows}

async def verify_invite_link(chat_id, link):
    try:
        from pyrogram.raw.functions.messages import GetExportedChatInvite
        peer = await bot.resolve_peer(chat_id)
        r = await bot.invoke(GetExportedChatInvite(peer=peer, link=link))
        inv = getattr(r, "invite", None)
        if inv is None:
            return {"state": "unknown"}
        return {"state": "ok", "request_needed": bool(getattr(inv, "request_needed", False)), "revoked": bool(getattr(inv, "revoked", False))}
    except Exception as ex:
        return {"state": "unknown", "error": str(ex)}

async def bot_rights(chat_id):
    try:
        me = await bot.get_chat_member(chat_id, "me")
    except Exception:
        return False, False
    if me.status == enums.ChatMemberStatus.OWNER:
        return True, True
    is_admin = me.status == enums.ChatMemberStatus.ADMINISTRATOR
    priv = getattr(me, "privileges", None)
    can_invite = bool(getattr(priv, "can_invite_users", False)) if priv else False
    return is_admin, can_invite

async def resolve_fsub_channel(message, val, want_request=False):
    fwd = get_fwd_chat(message)
    target, invite = None, None
    if fwd:
        target = fwd.id
    else:
        parts = (val or "").replace(",", " ").split()
        if not parts:
            raise ValueError("Channel ka post forward karo, ya ID / @username / link bhejo.")
        for p in parts:
            low = p.lower()
            if re.search(r"(t\.me|telegram\.me)/(\+|joinchat/)", low):
                invite = p if p.startswith("http") else "https://" + p
                continue
            m = re.search(r"(?:t\.me|telegram\.me)/c/(\d+)", low)
            if m:
                target = int("-100" + m.group(1)); continue
            if p.lstrip("-").isdigit():
                if p.startswith("-"): target = int(p)
                elif len(p) >= 13 and p.startswith("100"): target = int("-" + p)
                else: target = int("-100" + p)
                continue
            m = re.search(r"(?:t\.me|telegram\.me)/([A-Za-z0-9_]{4,})", p)
            if m:
                target = "@" + m.group(1); continue
            if p.startswith("@"):
                target = p
        if target is None:
            raise ValueError(
                "Sirf private invite / join-request link se channel ki ID nahi mil sakti.\n"
                "Private channel ke liye in me se koi ek karo:\n"
                "1) Channel ka koi post yaha forward karo\n"
                "2) ID aur link saath bhejo: -1001234567890 https://t.me/+AbCdEf"
            )
    try:
        chat = await bot.get_chat(target)
    except Exception as ex:
        raise ValueError(f"Bot is channel ko access nahi kar pa raha ({ex}).\nPehle bot ko us channel me ADMIN banao, phir dobara try karo.")

    username = getattr(chat, "username", None)
    title = chat.title or "Channel"
    is_public = bool(username)
    is_admin, can_invite = await bot_rights(chat.id)
    request_needed, link_state = None, "public"

    if is_public:
        link = f"https://t.me/{username}"
    elif invite:
        link = invite
        v = await verify_invite_link(chat.id, link)
        if v.get("state") == "ok":
            if v.get("revoked"):
                raise ValueError("Ye invite link revoke ho chuka hai. Naya link banao, ya sirf channel ID bhejo.")
            request_needed = v.get("request_needed")
            link_state = "verified"
        else:
            link_state = "unverified"
    else:
        link = None
        if want_request:
            try:
                inv = await bot.create_chat_invite_link(chat.id, name="Force Sub (Join Request)", creates_join_request=True)
                link, request_needed, link_state = inv.invite_link, True, "verified"
            except Exception:
                link = None
        if not link:
            link = getattr(chat, "invite_link", None)
        if not link:
            try:
                inv = await bot.create_chat_invite_link(chat.id, name="Force Sub")
                link, request_needed, link_state = inv.invite_link, False, "verified"
            except Exception:
                raise ValueError(
                    "Ye private channel hai aur bot invite link nahi bana paya.\n"
                    "Bot ko Admin banao aur 'Invite Users via Link' permission do, ya ID ke saath apna link bhejo:\n"
                    "-1001234567890 https://t.me/+AbCdEf"
                )
    return {"id": str(chat.id), "title": title, "link": link, "public": is_public,
            "bot_admin": is_admin, "can_invite": can_invite,
            "request_needed": request_needed, "link_state": link_state}

def describe_channel_checks(info):
    lines = ["✅ Channel mil gaya"]
    lines.append("✅ Bot admin hai" if info["bot_admin"] else "❌ Bot admin nahi hai (members verify nahi honge)")
    if info["public"]:
        lines.append("✅ Public link ready")
    else:
        lines.append("✅ Bot ke paas Invite permission hai" if info["can_invite"] else "⚠️ Bot ke paas 'Invite Users' permission nahi")
        if info["link_state"] == "verified" and info["request_needed"]:
            lines.append("✅ Link verified: JOIN REQUEST link")
        elif info["link_state"] == "verified":
            lines.append("⚠️ Link verified, lekin ye direct-join link hai")
        else:
            lines.append("⚠️ Link auto-verify nahi ho paya - chalega, par test kar lo")
    return lines

async def verify_fsub_entry(ch):
    try:
        chat = await bot.get_chat(_chat_ref(ch.get("id")))
    except Exception as ex:
        return False, [f"❌ Bot channel access nahi kar pa raha ({html.escape(str(ex)[:60])})"]
    ok = True
    lines = ["✅ Channel mil gaya"]
    is_admin, can_invite = await bot_rights(chat.id)
    lines.append("✅ Bot admin hai" if is_admin else "❌ Bot admin nahi hai")
    ok = ok and is_admin
    if getattr(chat, "username", None):
        lines.append("✅ Public channel")
    else:
        lines.append("✅ Invite permission hai" if can_invite else "⚠️ Invite permission nahi hai")
        ok = ok and can_invite
        link = ch.get("link")
        if not _fix_link(link):
            lines.append("❌ Invite link save nahi hai"); ok = False
        else:
            v = await verify_invite_link(chat.id, _fix_link(link))
            if v.get("state") == "ok":
                if v.get("revoked"):
                    lines.append("❌ Link revoke ho chuka hai"); ok = False
                elif v.get("request_needed"):
                    lines.append("✅ Link: JOIN REQUEST link")
                else:
                    lines.append("⚠️ Link: direct-join link")
            else:
                lines.append("⚠️ Link auto-verify nahi ho paya")
    return ok, lines

# ================= HOME MENU WITH OPTIONAL START PHOTO & FIRE EFFECT =================
async def send_home(user_id, first_name, config=None, token=None, client_obj=None, bot_title=None):
    config = config or await settings_col.find_one({"_id": "config"})
    text, btn = await get_home_menu(user_id, first_name, config, bot_title=bot_title)
    photo = get_start_photo(config)
    if photo and not token:
        visible_len = len(re.sub(r"<[^>]+>", "", text))
        if visible_len <= 1000:
            m = await api_send(user_id, text, kb=btn, photo=photo, token=token, client_obj=client_obj, effect_id=FIRE_EFFECT_ID)
            if m.id:
                return m
        else:
            await api_send(user_id, None, photo=photo, token=token, client_obj=client_obj)
    return await api_send(user_id, text, kb=btn, token=token, client_obj=client_obj, effect_id=FIRE_EFFECT_ID)

def start_photo_menu(config):
    photo = get_start_photo(config)
    status = f"{E_CHK} Set (users ko /start par dikhegi)" if photo else f"{E_CROSS} Not set (sirf text menu dikhega)"
    text = f"{E_GIFT} <i><b>Start Photo Settings</b>\n\n<b>Status:</b> {status}\n\nYaha se /start menu ki photo set, change ya remove kar sakte ho.</i>"
    rows = [[ibtn("Set / Change Photo", "adm_set_start_photo", style="success", icon=BTN_EMOJIS["add"])]]
    if photo:
        rows.append([ibtn("Preview", "adm_preview_start_photo", style="primary", icon=BTN_EMOJIS["start"]),
                     ibtn("Remove", "adm_remove_start_photo", style="danger", icon=BTN_EMOJIS["cross"])])
    rows.append([ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])])
    return text, {"inline_keyboard": rows}

async def startphoto_cmd(client, message):
    if not message.from_user or message.from_user.id not in ADMINS:
        return
    cid = message.chat.id
    cmd = message.command[0].lower()
    if cmd == "removestartphoto":
        await settings_col.update_one({"_id": "config"}, {"$set": {"start_photo": "none"}})
        return await api_send(cid, f"{E_CHK} <i>Start photo remove ho gayi.</i>")
    src = message if message.photo else (message.reply_to_message if message.reply_to_message and message.reply_to_message.photo else None)
    if not src:
        return await api_send(cid, f"{E_WRN} <i>Photo ko caption <code>/setstartphoto</code> ke saath bhejo, ya kisi photo ko reply karke <code>/setstartphoto</code> likho.</i>")
    await settings_col.update_one({"_id": "config"}, {"$set": {"start_photo": src.photo.file_id}})
    await api_send(cid, f"{E_CHK} <i>Start photo save ho gayi! Preview:</i>")
    await send_home(str(cid), html.escape(message.from_user.first_name or "Admin"))

BOT_TITLE = os.getenv("BOT_TITLE", "AIZEN DMS BOT")
DEV_HANDLE = os.getenv("DEV_HANDLE", "@TGNOWAIZEN")

async def get_home_menu(user_id, first_name, config, bot_title=None):
    u = await get_user(user_id)
    remaining, free_limit = free_remaining(u, config)
    has_prem = u.get("premium_expiry", 0) > time.time()
    title_disp = bot_title or BOT_TITLE

    if int(user_id) in ADMINS:
        quota = "👑 <b>Admin Access</b> - Unlimited DMs"
    elif has_prem:
        quota = f"👑 <b>Premium Active</b> until {get_ist_ts_str(u['premium_expiry'])}"
    elif remaining <= 0:
        quota = "❌ <b>Free Trial finished.</b>\n💎 Upgrade to VIP Premium to continue."
    else:
        quota = f"✅ <b>Free Trial:</b> {remaining} / {free_limit} DM(s) remaining.\n💎 Premium removes this bot-side free quota while active."

    text = f"""✦ <b><i>{html.escape(title_disp)}</i></b> ✦
<i>Premium Mass DM & Marketing Automation</i>

Welcome to the most advanced and secure Telegram automation engine.

━━━━━━━━━━━━━━━━━━━━
👤 <b>User Profile:</b> {first_name}
🆔 <b>Account ID:</b> {user_id}
⚡ <b>Server Node:</b> 🟢 100% Online
━━━━━━━━━━━━━━━━━━━━

{quota}

Developed by - {DEV_HANDLE}"""

    btns = [
        [ibtn("🚀 FAST Forward DM", "set_fwd_msg", style="primary"), ibtn("📩 JOIN REQUEST DM", "start_dm", style="success")],
        [ibtn("🧲 Scrape Group / Comments", "scrape_group", style="success"), ibtn("🤖 Create Own Bot", "cloner_menu", style="primary")],
        [ibtn("📈 Link Tracker", "link_tracker_menu", style="primary"), ibtn("🧠 AI Auto Reply", "auto_reply_menu", style="success")],
        [ibtn("🎟 Redeem", "promo_redeem", style="success"), ibtn("🎁 Invite & Earn", "invite_earn", style="success")],
        [ibtn("💎 VIP Premium", "buy_premium", style="danger"), ibtn("👤 My Account", "my_account", style="success")],
        [ibtn("✍️ Set Message", "set_msg", style="primary"), ibtn("🆔 Get ID", "get_id_menu", style="success")],
        [ibtn("➕ Add Session", "add_session", style="success"), ibtn("➖ Remove Session", "remove_session", style="danger")],
        [ibtn("📚 Tutorial & Terms", "how_to_use", style="primary"), ibtn("🆘 Support", url="https://t.me/TGNOWAIZEN", style="danger")],
    ]
    return text, {"inline_keyboard": btns}

# ================= 1. CHILD-BOT / RESELLER CLONER ENGINE =================
async def start_child_bot_instance(bot_id_str, info):
    if bot_id_str in CHILD_BOT_CLIENTS:
        return True
    tok = info.get("token")
    owner_id = str(info.get("owner_id"))
    brand_title = info.get("title") or "DMS PRO BOT"
    if not tok:
        return False
    try:
        c = Client(f"child_{bot_id_str}", api_id=API_ID, api_hash=API_HASH, bot_token=tok, in_memory=True)

        @c.on_message(filters.command("start") & filters.private)
        async def _child_start(cli, msg):
            uid = str(msg.chat.id)
            await get_user(uid)
            cfg = await settings_col.find_one({"_id": "config"})
            fn = html.escape(msg.from_user.first_name if msg.from_user else "User")
            await send_home(uid, fn, cfg, token=tok, client_obj=cli, bot_title=brand_title)

        @c.on_callback_query()
        async def _child_cb(cli, q: CallbackQuery):
            try: await q.answer()
            except Exception: pass
            uid = str(q.message.chat.id)
            cfg = await settings_col.find_one({"_id": "config"})
            if q.data == "back_home":
                fn = html.escape(q.from_user.first_name if q.from_user else "User")
                text, btn = await get_home_menu(uid, fn, cfg, bot_title=brand_title)
                await safe_edit(q, text, kb=btn, token=tok, client_obj=cli)
            elif q.data == "buy_premium":
                text = f"{E_PREM} <i><b>VIP Subscription Plans ({html.escape(brand_title)})</b>\n\n<b>1 Day:</b> ₹{cfg.get('price_1d_inr')}\n<b>3 Days:</b> ₹{cfg.get('price_3d_inr')}\n<b>7 Days:</b> ₹{cfg.get('price_7d_inr')}\n<b>1 Month:</b> ₹{cfg.get('price_1m_inr')}\n\nTo launch full DM campaigns, open the Master Engine or upgrade below:</i>"
                btn = {"inline_keyboard": [
                    [ibtn("🚀 Open Full Automation Engine", url=f"https://t.me/{(await bot.get_me()).username}", style="success")],
                    [ibtn("Back", "back_home", style="danger")]
                ]}
                await safe_edit(q, text, kb=btn, token=tok, client_obj=cli)
            else:
                me_main = await bot.get_me()
                text = f"{E_START} <i><b>{html.escape(brand_title)} Cloud Engine</b>\n\nYour session & campaign controls are powered by our high-speed cluster. Click below to manage sessions or launch DMs:</i>"
                btn = {"inline_keyboard": [
                    [ibtn("⚡ Launch on Cloud Node", url=f"https://t.me/{me_main.username}?start=ref_{owner_id}", style="success")],
                    [ibtn("Back to Menu", "back_home", style="primary")]
                ]}
                await safe_edit(q, text, kb=btn, token=tok, client_obj=cli)

        await c.start()
        CHILD_BOT_CLIENTS[bot_id_str] = c
        return True
    except Exception as ex:
        print(f"[ChildBot] Failed to start {bot_id_str}: {ex}")
        return False

async def stop_child_bot_instance(bot_id_str):
    c = CHILD_BOT_CLIENTS.pop(bot_id_str, None)
    if c:
        try: await c.stop()
        except Exception: pass

# ================= 2. RAZORPAY / INSTANT AUTO-PAY HELPER =================
async def create_razorpay_link(rzp_key, amount_inr, user_id, days):
    try:
        key_id, key_secret = rzp_key.split(":", 1)
        auth_b64 = base64.b64encode(f"{key_id.strip()}:{key_secret.strip()}".encode()).decode()
        url = "https://api.razorpay.com/v1/payment_links"
        payload = {
            "amount": int(float(amount_inr) * 100),
            "currency": "INR",
            "description": f"VIP {days} Days - User {user_id}",
            "reference_id": f"VIP_{user_id}_{int(time.time())}",
            "notes": {"user_id": str(user_id), "days": str(days)}
        }
        headers = {"Authorization": f"Basic {auth_b64}", "Content-Type": "application/json"}
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=payload, headers=headers, timeout=15) as resp:
                data = await resp.json()
                if resp.status in (200, 201) and data.get("short_url"):
                    return data["id"], data["short_url"], None
                return None, None, data.get("error", {}).get("description", "Gateway rejected request")
    except Exception as ex:
        return None, None, str(ex)

async def check_razorpay_link(rzp_key, plink_id):
    try:
        key_id, key_secret = rzp_key.split(":", 1)
        auth_b64 = base64.b64encode(f"{key_id.strip()}:{key_secret.strip()}".encode()).decode()
        url = f"https://api.razorpay.com/v1/payment_links/{plink_id}"
        headers = {"Authorization": f"Basic {auth_b64}"}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, timeout=15) as resp:
                data = await resp.json()
                return data.get("status") == "paid"
    except Exception:
        return False

# ================= 3. AI SMART AUTO-REPLY ENGINE =================
async def generate_ai_reply(user_cfg, global_cfg, incoming_text, sender_name):
    api_key = (user_cfg.get("ai_api_key") or "").strip()
    if not api_key:
        gk = str(global_cfg.get("global_ai_key", "none") or "").strip()
        if gk.lower() not in ("none", "not_set", ""):
            api_key = gk

    prompt = (user_cfg.get("ai_prompt") or "You are a helpful sales assistant. Reply shortly in Hinglish.").strip()
    model = (user_cfg.get("ai_model") or global_cfg.get("global_ai_model") or "llama-3.1-8b-instant").strip()
    api_url = str(global_cfg.get("global_ai_url") or "https://api.groq.com/openai/v1/chat/completions").strip()

    if not api_key:
        low = incoming_text.lower()
        if any(w in low for w in ["price", "rate", "kitna", "cost", "plan", "buy"]):
            return f"Hey {sender_name}! 👋 Our VIP plans start at just ₹25. Let me know which plan you want and I'll share payment details right away! 💎"
        if any(w in low for w in ["upi", "pay", "qr", "payment"]):
            return f"Sure {sender_name}! Send 'ready' and I'll share the payment details so your access activates instantly. ⚡"
        return (user_cfg.get("auto_reply_text") or f"Hey {sender_name}! Thanks for messaging. How can I help you today?").strip()

    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": f"{prompt}\nKeep replies under 35 words, natural and persuasive."},
            {"role": "user", "content": f"Customer ({sender_name}): {incoming_text}"}
        ],
        "max_tokens": 120,
        "temperature": 0.7
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(api_url, json=payload, headers=headers, timeout=15) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    ans = data["choices"][0]["message"]["content"].strip()
                    if ans:
                        return ans
    except Exception as ex:
        print(f"[AI-Reply] API fallback: {ex}")
    return (user_cfg.get("auto_reply_text") or "Hello! I will get back to you shortly.").strip()

# ================= TARGET PARSER & CHAT HELPERS =================
def _parse_tg_target(text):
    t = (text or "").strip()
    if not t: return None
    if re.fullmatch(r"-?\d{5,}", t): return int(t)
    m = re.search(r"t\.me/c/(\d+)", t)
    if m: return int(f"-100{m.group(1)}")
    m = re.search(r"(?:https?://)?(?:t\.me|telegram\.me|telegram\.dog)/(\+[\w-]+|joinchat/[\w-]+|[A-Za-z0-9_]{4,})", t)
    if m:
        part = m.group(1)
        if part.startswith("+") or part.startswith("joinchat/"):
            return ("invite", f"https://t.me/{part}")
        return part
    t = t.lstrip("@")
    if re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{3,31}", t): return t
    return None

def _get_fwd_user(message):
    fu = getattr(message, "forward_from", None)
    if fu: return fu
    origin = getattr(message, "forward_origin", None)
    return getattr(origin, "sender_user", None) if origin else None

def _chat_type_label(chat):
    name = str(getattr(getattr(chat, "type", None), "name", "") or "").upper()
    return {"CHANNEL": "📢 Channel", "SUPERGROUP": "👥 Supergroup", "GROUP": "👥 Group", "PRIVATE": "👤 User", "BOT": "🤖 Bot"}.get(name, name.title() or "Chat")

def _getid_kb(again_cb):
    return {"inline_keyboard": [
        [ibtn("🔁 Check Another", again_cb, style="success")],
        [ibtn("🔙 Back", "get_id_menu", style="primary"), ibtn("🏠 Main Menu", "back_home", style="danger")],
    ]}

async def get_chat_safely(client, raw_link, fallback_id):
    try:
        parsed_id = int(fallback_id) if str(fallback_id).lstrip('-').isdigit() else fallback_id
        return await client.get_chat(parsed_id)
    except Exception: pass
    link = str(raw_link).strip()
    if "t.me/" in link:
        if "+" in link or "joinchat" in link:
            hash_str = link.split("+")[-1].replace("/", "") if "+" in link else link.split("joinchat/")[-1].replace("/", "")
            try: return await client.join_chat(link)
            except UserAlreadyParticipant:
                try:
                    res = await client.invoke(CheckChatInvite(hash=hash_str))
                    title = getattr(res, 'title', None)
                    if not title and hasattr(res, 'chat'): title = getattr(res.chat, 'title', None)
                    if title:
                        async for d in client.get_dialogs(limit=5000):
                            if d.chat and d.chat.title == title: return d.chat
                except Exception: pass
            except Exception: pass
        else:
            username = "@" + link.split("t.me/")[-1].split("/")[0].replace("@", "")
            try: return await client.get_chat(username)
            except Exception: pass
    parsed_id_str = str(fallback_id)
    async for d in client.get_dialogs(limit=5000):
        if str(d.chat.id) == parsed_id_str or (d.chat.username and d.chat.username.lower() == parsed_id_str.replace("@", "").lower()): return d.chat
    raise Exception("Chat Link Unresolved! Ensure the link is valid or the alt account is Admin in the target group.")

# ================= REAL COMMENT & HIDDEN-MEMBER SCRAPER =================
async def run_real_scraper(user_id, input_link, msg_to_edit):
    u = await get_user(user_id)
    sessions = u.get("sessions", [])
    if not sessions:
        return await api_edit(msg_to_edit.chat.id, msg_to_edit.id, f"{E_WRN} <i><b>No Session Connected!</b> Add a Telegram account session first to scrape groups/comments.</i>", {"inline_keyboard": [[ibtn("Add Session", "add_session", style="success")], [ibtn("Back", "back_home", style="danger")]]})

    was_ar = bool(u.get("auto_reply_enabled", False))
    if was_ar:
        await stop_auto_reply_sessions(user_id)

    ub = None
    try:
        ub = Client(f"scrape_{user_id}_{int(time.time())}", api_id=API_ID, api_hash=API_HASH, session_string=sessions[0], in_memory=True)
        await ub.start()
        chat = await get_chat_safely(ub, input_link, input_link)
        chat_title = chat.title or str(chat.id)

        scraped_map = {}
        scan_chat_id = chat.id

        if chat.type == enums.ChatType.CHANNEL:
            full_chat = await ub.get_chat(chat.id)
            if getattr(full_chat, "linked_chat", None):
                scan_chat_id = full_chat.linked_chat.id
                chat_title = f"{chat_title} (Comments)"

        try:
            async for m in ub.get_chat_members(scan_chat_id, limit=1000):
                if m.user and not m.user.is_bot and not m.user.is_deleted:
                    scraped_map[m.user.id] = f"@{m.user.username}" if m.user.username else (m.user.first_name or str(m.user.id))
        except Exception:
            pass

        try:
            async for msg in ub.get_chat_history(scan_chat_id, limit=1500):
                if msg.from_user and not msg.from_user.is_bot and not msg.from_user.is_deleted:
                    scraped_map[msg.from_user.id] = f"@{msg.from_user.username}" if msg.from_user.username else (msg.from_user.first_name or str(msg.from_user.id))
        except Exception:
            pass

        await ub.stop()
        ub = None

        ids_list = list(scraped_map.keys())
        if not ids_list:
            return await api_edit(msg_to_edit.chat.id, msg_to_edit.id, f"{E_WRN} <i><b>No active users found!</b> Make sure your session has joined the group/discussion chat.</i>", {"inline_keyboard": [[ibtn("Back to Menu", "back_home", style="danger")]]})

        await users_col.update_one(
            {"_id": user_id},
            {"$set": {"scraped_users": ids_list, "scraped_title": chat_title}}
        )

        lines = [f"{uid} | {name}" for uid, name in scraped_map.items()]
        bio = io.BytesIO("\n".join(lines).encode("utf-8"))
        bio.name = f"scraped_{len(ids_list)}_users.txt"
        await bot.send_document(int(user_id), document=bio, caption=f"🧲 <b>Scraped Users Export</b>\nTarget: {html.escape(chat_title)}\nTotal Extracted: <b>{len(ids_list)}</b>")

        res_text = f"{E_CHK} <i><b>Scraping Completed!</b>\n\n{E_TRI} <b>Target:</b> {html.escape(chat_title)}\n{E_STAT} <b>Active / Commenter IDs Saved:</b> <b>{len(ids_list)}</b>\n\nYou can now DM all scraped users directly!</i>"
        btn = {"inline_keyboard": [
            [ibtn("🚀 DM Scraped Users Now", "tgt_scraped", style="success")],
            [ibtn("Back to Menu", "back_home", style="primary")]
        ]}
        await api_edit(msg_to_edit.chat.id, msg_to_edit.id, res_text, btn)
    except Exception as ex:
        if ub:
            try: await ub.stop()
            except Exception: pass
        await api_edit(msg_to_edit.chat.id, msg_to_edit.id, f"{E_CROSS} <i><b>Scraper Error:</b>\n<code>{html.escape(str(ex))}</code></i>", {"inline_keyboard": [[ibtn("Back to Menu", "back_home", style="danger")]]})
    finally:
        if was_ar:
            await start_auto_reply_sessions(user_id)

async def check_and_show_stats(client, user_id, user_data, config, input_link, msg_to_edit, save_new=False):
    userbot = None
    try:
        userbot = Client(f"check_{user_id}_{int(time.time())}", api_id=API_ID, api_hash=API_HASH, session_string=user_data['sessions'][0], in_memory=True)
        await userbot.start(); await asyncio.sleep(1)
        chat = await get_chat_safely(userbot, input_link, input_link)
        real_chat_id = chat.id; chat_title = chat.title

        try:
            peer = await userbot.resolve_peer(real_chat_id)
            r = await userbot.invoke(GetChatInviteImporters(peer=peer, requested=True, offset_date=0, offset_user=InputUserEmpty(), limit=1))
            pending_count = getattr(r, "count", 0)
        except Exception as api_err:
            if "CHAT_ADMIN_REQUIRED" in str(api_err):
                await userbot.stop()
                err_text = f"{E_WRN} <i><b>Admin Privileges Required!</b>\n\nYour connected session account MUST be an Admin in <b>{html.escape(chat_title)}</b> to read join requests.\n\nPromote your account with 'Add Users' permissions, then try again.</i>"
                btn = {"inline_keyboard": [[ibtn("Back Menu", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])]]}
                return await api_edit(msg_to_edit.chat.id, msg_to_edit.id, err_text, btn)
            pending_count = 0

        await userbot.stop()

        if user_id not in USER_STATES: USER_STATES[user_id] = {}
        USER_STATES[user_id]["link"] = str(real_chat_id); USER_STATES[user_id]["raw_link"] = str(input_link); USER_STATES[user_id]["state"] = None

        if save_new:
            new_ch = {"id": str(real_chat_id), "title": chat_title, "link": str(input_link)}
            exists = any(str(existing.get("id")) == str(real_chat_id) for existing in user_data.get("saved_channels", []))
            if not exists: await users_col.update_one({"_id": user_id}, {"$push": {"saved_channels": new_ch}})

        msg_delay = int(config.get("msg_delay") or 0)
        expected_sec = int(pending_count) * msg_delay
        h, rem = divmod(expected_sec, 3600); m, s = divmod(rem, 60)
        duration_str = f"{h}h {m}m" if h > 0 else (f"{m}m {s}s" if m > 0 else f"{s}s")

        stats_text = f"{E_CHK} <i><b>Channel Found:</b> {html.escape(chat_title)}\n{E_PROF} <b>Pending Requests:</b> {pending_count}\n{E_WAIT} <b>Estimated Duration:</b> ~{duration_str}</i>"
        await api_edit(msg_to_edit.chat.id, msg_to_edit.id, stats_text)

        sessions = user_data['sessions']
        if len(sessions) <= 1:
            USER_STATES[user_id]["sess_idx"] = "all"; USER_STATES[user_id]["state"] = "WAITING_LIMIT"
            await api_send(user_id, f"{E_STAT} <i><b>How many DMs would you like to send?</b>\n(Please send a numeric amount)</i>", {"inline_keyboard": [[ibtn("Cancel", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])]]})
        else:
            text = f"{E_SYNC} <i><b>Multiple Accounts Detected!</b>\nSelect which account to deploy:</i>"
            btns = [[ibtn(f"Account {i+1}", f"selsess_{i}", style="primary", icon=BTN_EMOJIS["user"])] for i in range(len(sessions))]
            btns.append([ibtn("Deploy All Accounts", "selsess_all", style="success", icon=BTN_EMOJIS["tick"])])
            btns.append([ibtn("Cancel", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])])
            await api_send(user_id, text, {"inline_keyboard": btns})
    except Exception as e_err:
        if userbot:
            try: await userbot.stop()
            except: pass
        err_text = f"{E_CROSS} <i><b>Channel Connection Failed:</b>\n<code>{html.escape(str(e_err))}</code>\n\nEnsure the invite link is valid and your account is a member/admin.</i>"
        try: await api_edit(msg_to_edit.chat.id, msg_to_edit.id, err_text, {"inline_keyboard": [[ibtn("Back", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])]]})
        except: await api_send(user_id, err_text)

# ULTRA FAST CONCURRENT SENDING ENGINE
async def bounded_send(semaphore, client, target_id, m_type, m_cont, m_cap):
    async with semaphore:
        try:
            if m_type == "photo": await client.send_photo(target_id, photo=m_cont, caption=m_cap)
            elif m_type == "forward_link":
                ch_username, m_id = m_cont.split("|")
                await client.forward_messages(target_id, ch_username, int(m_id))
            else: await client.send_message(target_id, m_cont)
            return True
        except FloodWait as fw:
            await asyncio.sleep(fw.value)
            return False
        except Exception: return False

def _match_user_filter(user_obj, filter_type):
    if not user_obj or filter_type == "flt_all":
        return True
    if filter_type == "flt_premium":
        return bool(getattr(user_obj, "is_premium", False))
    st = getattr(user_obj, "status", None)
    if filter_type == "flt_recent":
        return st in (enums.UserStatus.ONLINE, enums.UserStatus.RECENTLY)
    if filter_type == "flt_active":
        return st in (enums.UserStatus.ONLINE, enums.UserStatus.RECENTLY, enums.UserStatus.LAST_WEEK)
    return True

async def setup_and_execute_dm(user_id, limit, filter_type, delay_mins, is_free, channel_link, raw_link, sess_idx, client):
    was_auto_reply = False
    try:
        user_data = await get_user(user_id)
        config = await settings_col.find_one({"_id": "config"})
        msg_delay = int(config.get("msg_delay") or 0)
        un = f"(@{user_data.get('username')})" if user_data.get('username') and user_data.get('username') != "N/A" else ""

        if delay_mins > 0:
            await api_send(user_id, f"{E_CAL} <i><b>Campaign Scheduled!</b>\nYour Mass DM task will begin automatically in {delay_mins} minutes.</i>")
            await asyncio.sleep(delay_mins * 60)

        user_data = await get_user(user_id)
        if int(user_id) not in ADMINS and not (user_data.get("premium_expiry", 0) > time.time()):
            rem_free, _total_free = free_remaining(user_data, config)
            if rem_free <= 0:
                return await api_send(user_id, f"{E_WRN} <i><b>Trial Limit Reached!</b>\nYour free trial DMs are finished. Please upgrade to VIP.</i>", {"inline_keyboard": [[ibtn("BUY PREMIUM", "buy_premium", style="success", icon=BTN_EMOJIS["diamond"])]]})
            limit = min(int(limit), rem_free)

        if user_id in AUTO_REPLY_CLIENTS and AUTO_REPLY_CLIENTS[user_id]:
            was_auto_reply = True
            await stop_auto_reply_sessions(user_id)

        sessions_db = user_data.get("sessions", [])
        sessions_to_use = sessions_db if sess_idx == "all" else [sessions_db[int(sess_idx)]]

        valid_clients = []
        for idx, s in enumerate(sessions_to_use):
            try:
                c = Client(f"ub_{user_id}_{int(time.time())}_{idx}", api_id=API_ID, api_hash=API_HASH, session_string=s, in_memory=True)
                await c.start()
                valid_clients.append(c)
            except Exception: pass

        if not valid_clients:
            return await api_send(user_id, f"{E_WRN} <i><b>All selected sessions are invalid or expired!</b> Please re-add your session.</i>")

        clients = valid_clients
        is_alt_dms = (channel_link == "ALT_DMS")
        is_scraped = (channel_link == "SCRAPED_USERS")
        chat_title = "Active Dialog DMs" if is_alt_dms else (user_data.get("scraped_title", "Scraped Users") if is_scraped else "Target Channel")
        chat_id_to_use = channel_link if (is_alt_dms or is_scraped) else None

        if not is_alt_dms and not is_scraped:
            target_raw = str(config.get("free_channel_link", "none")) if is_free else str(raw_link)
            fallback_id = config.get("free_channel_id", "none") if is_free else channel_link
            try:
                chat = await get_chat_safely(clients[0], target_raw, fallback_id)
                chat_id_to_use = chat.id; chat_title = chat.title
            except Exception as ce:
                for c in clients:
                    try: await c.stop()
                    except: pass
                return await api_send(user_id, f"{E_WRN} <i><b>Could not access channel:</b> {ce}</i>")

        ACTIVE_TASKS[user_id] = {"status": "running", "sent": 0, "limit": limit, "start_time": time.time(), "target": html.escape(chat_title)}
        chat_id_str = str(chat_id_to_use)
        messaged_list = user_data.get("messaged_users", {}).get(chat_id_str, [])
        count, skipped, failed = 0, 0, 0

        f_map = {"flt_all": "All Pending Users", "flt_recent": "Recently Active", "flt_active": "Active Members", "flt_premium": "VIP Premium Users"}
        f_name = f_map.get(filter_type, "All Pending Users")
        eta_str = get_ist_ts_str(time.time() + (limit * msg_delay), "%I:%M %p (IST)")

        start_text = f"{E_START} <i><b>Mass DM Campaign Launched!</b>\n\n{E_TRI} <b>Target:</b> {html.escape(chat_title)}\n{E_STAT} <b>Volume:</b> {limit}\n{E_SYNC} <b>Accounts:</b> {len(clients)}\n{E_DOT} <b>Target Filter:</b> {f_name}\n{E_WAIT} <b>Expected ETA:</b> {eta_str}\n\n<b>Commands:</b> <code>/chk</code> , <code>/pause</code> , <code>/resume</code> , <code>/stop</code></i>"
        await api_send(user_id, start_text, effect_id=FIRE_EFFECT_ID)

        log_channel = config.get("log_channel", "none")
        if log_channel != "none":
            try:
                lc_id = int(log_channel) if str(log_channel).replace("-", "").isdigit() else log_channel
                await api_send(lc_id, f"{E_START} <i><b>Campaign Order</b>\nUser: <code>{user_id}</code> {un}\nTarget: {html.escape(chat_title)}\nLimit: {limit}</i>")
            except Exception: pass

        try:
            target_ids = []
            if is_alt_dms:
                for curr_client in clients:
                    async for dialog in curr_client.get_dialogs():
                        if dialog.chat and dialog.chat.type == enums.ChatType.PRIVATE:
                            tid = dialog.chat.id
                            if tid not in [777000, curr_client.me.id if hasattr(curr_client, "me") and curr_client.me else 0]:
                                target_ids.append(tid)
            elif is_scraped:
                target_ids = [int(x) for x in user_data.get("scraped_users", [])]
            else:
                async for request in clients[0].get_chat_join_requests(chat_id_to_use):
                    if _match_user_filter(request.user, filter_type):
                        target_ids.append(request.user.id)

            m_type = user_data.get("custom_msg_type", "text")
            m_cont = user_data.get("custom_msg") or "HELLO"
            m_cap = user_data.get("custom_caption", "")

            semaphore = asyncio.Semaphore(50)
            tasks, batch_ids = [], []

            async def run_batch():
                nonlocal count, failed, tasks, batch_ids
                if not tasks:
                    return
                results = await asyncio.gather(*tasks)
                for t_id, ok in zip(batch_ids, results):
                    if ok:
                        count += 1
                        messaged_list.append(t_id)
                    else:
                        failed += 1
                tasks, batch_ids = [], []
                if user_id in ACTIVE_TASKS:
                    ACTIVE_TASKS[user_id]["sent"] = count

            for tid in target_ids:
                task = ACTIVE_TASKS.get(user_id)
                if not task: break
                while task.get("status") == "paused":
                    await asyncio.sleep(1); task = ACTIVE_TASKS.get(user_id)
                    if not task: break
                if not task or task.get("status") == "stopped": break

                if count + len(tasks) >= limit:
                    await run_batch()
                    if count >= limit: break

                if str(tid) in messaged_list or tid in messaged_list:
                    skipped += 1; continue

                curr_client = clients[(count + len(tasks)) % len(clients)]
                tasks.append(bounded_send(semaphore, curr_client, tid, m_type, m_cont, m_cap))
                batch_ids.append(tid)

                if len(tasks) >= 100:
                    await run_batch()
                    if msg_delay > 0: await asyncio.sleep(msg_delay)

            await run_batch()

        except Exception as e_dm:
            await api_send(user_id, f"{E_CROSS} <i><b>Campaign Ended Prematurely:</b>\n<code>{html.escape(str(e_dm))}</code></i>")
        finally:
            for c in clients:
                try: await c.stop()
                except: pass

            today = get_ist_str("%Y-%m-%d")
            await users_col.update_one({"_id": str(user_id)}, {"$inc": {"total_dms": count, "daily_dms": count}, "$set": {f"messaged_users.{chat_id_str}": messaged_list, "last_date": today}})
            await settings_col.update_one({"_id": "config"}, {"$inc": {"global_dms": count}})

            success_log = config.get("success_log_channel", "none")
            if success_log != "none":
                try:
                    slc_id = int(success_log) if str(success_log).replace("-", "").isdigit() else success_log
                    await api_send(slc_id, f"{E_CHK} <i><b>Campaign Completed</b>\nUser: <code>{user_id}</code>\nTarget: {html.escape(chat_title)}\nTotal Sent: {count}</i>")
                except Exception: pass

            report = f"{E_STAT} <i><b>Post-Campaign Summary Report</b>\n\n{E_LNK} <b>Target Channel:</b> {html.escape(chat_title)}\n{E_CHK} <b>Delivered Successfully:</b> {count}\n{E_PLAY} <b>Skipped (Duplicates):</b> {skipped}\n{E_CROSS} <b>Failed/Blocked:</b> {failed}\n\n{E_SHD} <b>Account sessions:</b> Saved sessions remain connected in the bot.</i>"
            try: await api_send(user_id, report)
            except: pass
            if user_id in ACTIVE_TASKS: del ACTIVE_TASKS[user_id]

    except Exception as general_error:
        try: await api_send(user_id, f"{E_CROSS} <i><b>Campaign Guard Triggered:</b>\n<code>{html.escape(str(general_error))}</code></i>")
        except: pass
    finally:
        if was_auto_reply or (await get_user(user_id)).get("auto_reply_enabled", False):
            await start_auto_reply_sessions(user_id)

# ================= INBOUND PERSONAL-DM AUTO REPLY (STATIC + AI CLOSER) =================
async def _auto_reply_incoming(client, message):
    owner_id = getattr(client, "_auto_reply_owner_id", None)
    if not owner_id or not message.from_user or message.from_user.is_bot:
        return
    if message.from_user.id == getattr(getattr(client, "me", None), "id", None):
        return
    user = await get_user(owner_id)
    if not user.get("auto_reply_enabled", False):
        return

    key = (str(owner_id), str(message.chat.id))
    now = time.time()
    if now - AUTO_REPLY_COOLDOWN.get(key, 0) < 15:
        return

    mode = user.get("auto_reply_mode", "text")
    if mode == "ai":
        cfg = await settings_col.find_one({"_id": "config"})
        incoming_txt = message.text or message.caption or "Hello"
        sender_name = message.from_user.first_name or "Friend"
        reply_text = await generate_ai_reply(user, cfg, incoming_txt, sender_name)
    else:
        reply_text = (user.get("auto_reply_text") or "").strip()

    if not reply_text:
        return
    try:
        await message.reply_text(reply_text)
        AUTO_REPLY_COOLDOWN[key] = now
    except FloodWait as fw:
        await asyncio.sleep(min(fw.value, 30))
    except Exception as exc:
        print(f"Auto-reply error for owner {owner_id}: {exc}")

async def start_auto_reply_sessions(owner_id):
    owner_id = str(owner_id)
    user = await get_user(owner_id)
    if not user.get("auto_reply_enabled", False):
        return 0
    running = AUTO_REPLY_CLIENTS.setdefault(owner_id, {})
    for index, session_string in enumerate(user.get("sessions", [])):
        if index in running:
            continue
        try:
            session_client = Client(
                f"auto_reply_{owner_id}_{index}", api_id=API_ID, api_hash=API_HASH,
                session_string=session_string, in_memory=True
            )
            session_client._auto_reply_owner_id = owner_id
            session_client.add_handler(MessageHandler(_auto_reply_incoming, filters.private & filters.incoming))
            await session_client.start()
            running[index] = session_client
        except Exception as exc:
            print(f"Could not start auto-reply session {index} for {owner_id}: {exc}")
    return len(running)

async def stop_auto_reply_sessions(owner_id):
    owner_id = str(owner_id)
    clients = AUTO_REPLY_CLIENTS.pop(owner_id, {})
    for session_client in clients.values():
        try:
            await session_client.stop()
        except Exception:
            pass

async def show_auto_reply_menu(query, user_id):
    user = await get_user(user_id)
    enabled = bool(user.get("auto_reply_enabled", False))
    mode = user.get("auto_reply_mode", "text")
    status = "🟢 ON" if enabled else "🔴 OFF"
    mode_lbl = "🧠 AI Sales Closer" if mode == "ai" else "📝 Static Text"
    saved = html.escape((user.get("ai_prompt") if mode == "ai" else user.get("auto_reply_text")) or "")
    has_key = "✅ Custom Key Set" if (user.get("ai_api_key") or "").strip() else "🌐 Default / Built-in"
    text = (
        f"{E_ADM} <b>AI & Personal DM Auto Reply</b>\n\n"
        f"• <b>Status:</b> {status}\n"
        f"• <b>Mode:</b> {mode_lbl}\n"
        f"• <b>AI Engine:</b> {has_key}\n"
        f"• <b>Active Script/Prompt:</b>\n<code>{saved[:280]}</code>"
    )
    btns = [
        [ibtn("Disable Auto Reply" if enabled else "Enable Auto Reply", "auto_reply_toggle", style="danger" if enabled else "success")],
        [ibtn("Switch to Static Mode" if mode == "ai" else "🧠 Switch to AI Sales Mode", "auto_reply_mode_swap", style="primary")],
        [ibtn("📝 Set Static Reply", "auto_reply_set", style="primary"), ibtn("🧠 Set AI Prompt", "auto_reply_ai_prompt", style="success")],
        [ibtn("🔑 Set AI API Key (Groq/OpenAI)", "auto_reply_ai_key", style="primary")],
        [ibtn("Back to Main Menu", "back_home", style="danger", icon=BTN_EMOJIS["home"])],
    ]
    return await safe_edit(query, text, {"inline_keyboard": btns})

# ================= ROUTE HANDLERS =================
async def start_cmd(client, message):
    try:
        user_id = str(message.chat.id)
        is_new = (await users_col.find_one({"_id": user_id})) is None
        u = await get_user(user_id)
        if message.from_user and message.from_user.username:
            await users_col.update_one({"_id": user_id}, {"$set": {"username": message.from_user.username}})
        config = await settings_col.find_one({"_id": "config"})

        arg = message.command[1].strip() if len(message.command) > 1 else ""
        if arg.startswith("trk_"):
            code = arg[4:]
            tlinks = dict(config.get("tracked_links", {}))
            item = tlinks.get(code)
            if item:
                item["clicks"] = int(item.get("clicks", 0)) + 1
                uniq = list(item.get("unique_users", []))
                if user_id not in uniq:
                    uniq.append(user_id)
                item["unique_users"] = uniq
                tlinks[code] = item
                await settings_col.update_one({"_id": "config"}, {"$set": {"tracked_links": tlinks}})
                target_url = item.get("url", "https://t.me")
                title = html.escape(item.get("title") or "Destination Link")
                return await api_send(
                    user_id,
                    f"{E_LNK} <b>{title}</b>\n\nTap the button below to continue to your destination:",
                    {"inline_keyboard": [[ibtn("🔗 Open Destination Link", url=target_url, style="success")], [ibtn("🏠 Open Bot Menu", "back_home", style="primary")]]}
                )

        if is_new and arg:
            ref_id = arg.replace("ref_", "")
            if ref_id.isdigit() and ref_id != user_id:
                ref_user = await users_col.find_one({"_id": ref_id})
                if ref_user:
                    bonus = int(config.get("ref_bonus") or 50)
                    await users_col.update_one({"_id": user_id}, {"$set": {"referred_by": ref_id}})
                    await users_col.update_one({"_id": ref_id}, {"$inc": {"bonus_dms": bonus, "referrals": 1}})
                    try:
                        await api_send(ref_id, f"{E_GIFT} <i><b>New Referral Joined!</b>\nUser <code>{user_id}</code> joined via your link. You earned <b>+{bonus} Bonus DMs</b>!</i>")
                    except Exception:
                        pass

        if int(user_id) not in ADMINS:
            if u.get("banned"):
                return await api_send(user_id, f"{E_CROSS} <i><b>You are banned from using this bot.</b></i>")
            if config.get("maintenance"):
                return await api_send(user_id, f"{E_WRN} <i><b>Bot is under maintenance.</b> Please try again later.</i>")
            joined, not_joined_list = await check_force_join(user_id)
            if not joined:
                text, kb = build_fsub_prompt(not_joined_list)
                return await api_send(user_id, text, kb)

        first_name = html.escape(message.from_user.first_name if message.from_user else "User")
        await send_home(user_id, first_name, config)
    except Exception as e_start:
        print(f"Error in start_cmd: {e_start}")

async def shortcut_cmds(client, message):
    user_id = str(message.chat.id); cmd = message.command[0]; config = await settings_col.find_one({"_id": "config"})

    if int(user_id) not in ADMINS:
        joined, _ = await check_force_join(user_id)
        if not joined: return await api_send(user_id, f"{E_CROSS} <i><b>Please use /start to verify channels first.</b></i>")

    if user_id not in USER_STATES: USER_STATES[user_id] = {}

    if cmd == "myaccount":
        has_prem = await is_premium(user_id); u = await get_user(user_id)
        if has_prem:
            exp_str = get_ist_ts_str(u['premium_expiry'])
            status = f"{E_DIA} <i>VIP Premium\n{E_CAL} <b>Expiry:</b> {exp_str}</i>"
        else: status = f"{E_WAIT} <i>Free Tier</i>"
        text = f"{E_PROF} <i><b>User Account Details:</b>\n\n{E_ID} <b>ID:</b> <code>{user_id}</code>\n{E_SHD} <b>Plan Status:</b> {status}\n{E_ACT} <b>Connected Sessions:</b> {len(u.get('sessions', []))}\n{E_GIFT} <b>Referral Bonus DMs:</b> {u.get('bonus_dms', 0)}\n{E_STAT} <b>Lifetime DMs Sent:</b> {u.get('total_dms', 0)}</i>"
        await api_send(user_id, text, {"inline_keyboard": [[ibtn("Reset DM History", "reset_history", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif cmd == "buypremium":
        text = f"{E_PREM} <i><b>VIP Subscription Plans</b>\n\n<b>1 Day:</b> ₹{config.get('price_1d_inr')}\n<b>3 Days:</b> ₹{config.get('price_3d_inr')}\n<b>7 Days:</b> ₹{config.get('price_7d_inr')}\n<b>1 Month:</b> ₹{config.get('price_1m_inr')}\n\nSelect a subscription plan below:</i>"
        btn = {"inline_keyboard": [[ibtn("1 Day Plan", "plan_1", style="primary", icon=BTN_EMOJIS["diamond"]), ibtn("3 Days Plan", "plan_3", style="primary", icon=BTN_EMOJIS["diamond"])], [ibtn("7 Days Plan", "plan_7", style="success", icon=BTN_EMOJIS["diamond"]), ibtn("1 Month Plan", "plan_30", style="success", icon=BTN_EMOJIS["crown"])]]}
        await api_send(user_id, text, btn)

    elif cmd == "massdm":
        u = await get_user(user_id)
        if not u.get("sessions"): return await api_send(user_id, f"{E_CROSS} <i><b>No Active Sessions Found!</b> Please connect an account first.</i>")
        USER_STATES[user_id]["state"] = "WAITING_DM_LINK"
        await api_send(user_id, f"{E_START} <i><b>Start Mass DM Campaign</b>\nPlease provide your target channel link.</i>")

async def dm_controls(client, message):
    user_id = str(message.chat.id); cmd = message.command[0]
    if user_id not in ACTIVE_TASKS: return await api_send(user_id, f"{E_CROSS} <i><b>No active campaign currently running.</b></i>")
    if cmd == "chk":
        task = ACTIVE_TASKS[user_id]
        await api_send(user_id, f"{E_STAT} <i><b>Campaign Progress:</b> {task.get('status', 'running').title()}\n{E_TRI} <b>Target:</b> {task.get('target', 'Unknown')}\n{E_CHK} <b>Delivered:</b> {task.get('sent', 0)} / {task.get('limit', 0)}</i>")
    elif cmd == "pause": ACTIVE_TASKS[user_id]["status"] = "paused"; await api_send(user_id, f"{E_WAIT} <i><b>Campaign Paused!</b> Use /resume to continue.</i>")
    elif cmd == "resume": ACTIVE_TASKS[user_id]["status"] = "running"; await api_send(user_id, f"{E_PLAY} <i><b>Campaign Resumed!</b></i>")
    elif cmd == "stop": ACTIVE_TASKS[user_id]["status"] = "stopped"; await api_send(user_id, f"{E_STOP} <i><b>Campaign Halted!</b> Finalizing results...</i>")

async def check_total_public(client, message):
    config = await settings_col.find_one({"_id": "config"})
    await api_send(message.chat.id, f"{E_STAT} <i><b>Global Platform Metrics:</b>\nTotal Messages Delivered Worldwide: <b>{config.get('global_dms', 0)}</b></i>")

# ================= 🎛️ BUTTON-BASED ADMIN DASHBOARD =================
async def get_admin_dashboard(config):
    maint_status = f"{E_STOP} ON" if config.get("maintenance", False) else f"{E_DOT} OFF"
    total_users = await users_col.count_documents({})
    active_now = len(ACTIVE_TASKS)
    clones_cnt = len(config.get("child_bots", {}))
    rzp_set = "🟢 Active" if str(config.get("razorpay_key", "none")).lower() not in ("none", "not_set", "") else "🔴 Off"

    text = f"""{E_ADM} <i><b>Master Administration Terminal</b></i>

━━━━━━━━━━━━━━━━━━━━
{E_STAT} <i><b>Server Health & System Metrics:</b></i>
{E_PROF} <i><b>Total Registered Users:</b> <code>{total_users}</code></i>
{E_ACT} <i><b>Active DM Processes:</b> <code>{active_now}</code></i>
{E_START} <i><b>Active Child Clones:</b> <code>{clones_cnt}</code></i>
{E_GLOBE} <i><b>Lifetime Delivered DMs:</b> <code>{config.get('global_dms', 0)}</code></i>
{E_MONEY} <i><b>Gross Sales Revenue:</b> <code>₹{config.get('total_sales_inr', 0)}</code></i>
━━━━━━━━━━━━━━━━━━━━
{E_ADM} <i><b>System Status:</b></i>
• <i><b>Auto-Pay Gateway:</b> {rzp_set}</i>
• <i><b>Maintenance Mode:</b> {maint_status}</i>
━━━━━━━━━━━━━━━━━━━━
<i>Select any category below to manage configurations:</i>"""

    btns = [
        [ibtn("Stats & Insights", "adm_stats", style="primary", icon=BTN_EMOJIS["stats"]), ibtn("Sales & Revenue", "adm_sales", style="success", icon=BTN_EMOJIS["money"])],
        [ibtn(f"Live Tasks ({active_now})", "adm_ongoing", style="primary", icon=BTN_EMOJIS["start"]), ibtn("Broadcast Message", "adm_broadcast", style="success", icon=BTN_EMOJIS["globe"])],
        [ibtn("Payment Gateways", "adm_cat_pay", style="primary", icon=BTN_EMOJIS["money"]), ibtn("Subscription Pricing", "adm_cat_price", style="primary", icon=BTN_EMOJIS["diamond"])],
        [ibtn("Channels & ForceSub", "adm_cat_channels", style="primary", icon=BTN_EMOJIS["target"]), ibtn("User Directory", "adm_cat_users", style="primary", icon=BTN_EMOJIS["user"])],
        [ibtn("Operational Limits", "adm_cat_limits", style="primary", icon=BTN_EMOJIS["setting"]), ibtn("Start Photo", "adm_start_photo", style="primary", icon=BTN_EMOJIS["gift"])],
        [ibtn(f"🤖 Child Bots ({clones_cnt})", "adm_child_bots", style="primary"), ibtn("🧠 Global AI Key", "adm_ask_aikey", style="success")],
        [ibtn("🎟️ Create Redeem Code", "adm_create_promo", style="success", icon=BTN_EMOJIS["gift"])],
        [ibtn(f"Maintenance: {'OFF' if config.get('maintenance') else 'ON'}", "adm_toggle_maint", style="success" if config.get('maintenance') else "danger", icon=BTN_EMOJIS["shield"])],
        [ibtn("Exit Admin Terminal", "adm_close", style="danger", icon=BTN_EMOJIS["cross"])]
    ]
    return text, {"inline_keyboard": btns}

async def admin_panel(client, message):
    if message.from_user.id not in ADMINS: return
    config = await settings_col.find_one({"_id": "config"})
    text, kb = await get_admin_dashboard(config)
    await api_send(message.chat.id, text, kb=kb)

async def master_admin_cmds(client, message):
    if message.from_user.id not in ADMINS: return
    cmd = message.command[0]
    if cmd == "createpromo":
        USER_STATES[str(message.chat.id)] = {"state": "ADM_WAIT_CREATE_PROMO"}
        return await api_send(message.chat.id, f"{E_GIFT} <b>Create Promo Code</b>\nSend code name and number of days, e.g. <code>EIZEN 100</code>. Each code can be claimed only once.\nType /cancel to cancel.")
    elif cmd in ["setfreerequest"]:
        if len(message.command) < 2: return await api_send(message.chat.id, f"{E_CROSS} <i>Usage: <code>/{cmd} [Link]</code></i>")
        await settings_col.update_one({"_id": "config"}, {"$set": {"free_request_link": message.command[1]}})
        await api_send(message.chat.id, f"{E_CHK} <i>Free request link updated successfully.</i>")
    elif cmd == "maintenance":
        if len(message.command) < 2: return await api_send(message.chat.id, f"{E_CROSS} <i>Usage: <code>/maintenance [on/off]</code></i>")
        val = message.command[1].lower() == "on"
        await settings_col.update_one({"_id": "config"}, {"$set": {"maintenance": val}})
        await api_send(message.chat.id, f"{E_CHK} <i>Maintenance mode set to {'ON' if val else 'OFF'}.</i>")
    elif cmd == "reqall":
        if len(message.command) == 1:
            await settings_col.update_one({"_id": "config"}, {"$set": {"reqall_id": "none"}})
            await api_send(message.chat.id, f"{E_CHK} <i>Mandatory request channel disabled.</i>")
        elif len(message.command) >= 3:
            await settings_col.update_one({"_id": "config"}, {"$set": {"reqall_id": message.command[1], "reqall_link": message.command[2]}})
            await api_send(message.chat.id, f"{E_CHK} <i>Mandatory request channel updated.</i>")
    elif cmd == "setmanual":
        if len(message.command) < 2: return await api_send(message.chat.id, f"{E_CROSS} <i>Usage: <code>/setmanual name@upi</code></i>")
        await settings_col.update_one({"_id": "config"}, {"$set": {"upi_manual": message.command[1]}})
        await api_send(message.chat.id, f"{E_CHK} <i>Configuration parameter updated.</i>")
    elif cmd in ["setprice1d", "setprice3d", "setprice7d", "setprice1m"]:
        tk = cmd.replace("setprice", "")
        await settings_col.update_one({"_id": "config"}, {"$set": {f"price_{tk}_inr": message.command[1]}})
        await api_send(message.chat.id, f"{E_CHK} <i>Subscription rate updated.</i>")
    elif cmd in ["setlogchannel", "setsuccesslog", "setleaderboard", "setfreechannel"]:
        k = cmd.replace("set", "")
        if "freechannel" in cmd: await settings_col.update_one({"_id": "config"}, {"$set": {"free_channel_id": message.command[1], "free_channel_link": message.command[2]}})
        else: await settings_col.update_one({"_id": "config"}, {"$set": {f"{k}_channel" if "log" not in cmd else k: message.command[1]}})
        await api_send(message.chat.id, f"{E_CHK} <i>System channel route updated.</i>")
    elif cmd in ["setfreetrial", "setldbtime", "setdelay", "setfreereq", "setrefbonus"]:
        if len(message.command) < 2: return await api_send(message.chat.id, f"{E_CROSS} <i>Usage: <code>/{cmd} [Number]</code></i>")
        km = {"setfreetrial": "free_trial_limit", "setdelay": "msg_delay", "setldbtime": "ldb_time", "setfreereq": "free_req_limit", "setrefbonus": "ref_bonus"}
        await settings_col.update_one({"_id": "config"}, {"$set": {km[cmd]: int(message.command[1])}})
        await api_send(message.chat.id, f"{E_CHK} <i>Value updated successfully.</i>")
    elif cmd == "ongoing":
        if not ACTIVE_TASKS: return await api_send(message.chat.id, "<i>No tasks are running currently.</i>")
        text = f"{E_SYNC} <i><b>Ongoing Campaigns:</b></i>\n"
        for uid, t in ACTIVE_TASKS.items(): text += f"<i>ID: <code>{uid}</code> | Target: {t['target']} | Sent: {t['sent']}/{t['limit']}</i>\n"
        await api_send(message.chat.id, text)
    elif cmd == "sales":
        config = await settings_col.find_one({"_id": "config"}); history = config.get("sales_history", {})
        t_str = get_ist_str("%Y-%m-%d"); y_str = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 86400 + 19800))
        l_30 = sum(history.get(time.strftime("%Y-%m-%d", time.gmtime(time.time() - (i * 86400) + 19800)), 0) for i in range(30))
        text = f"{E_MONEY} <i><b>Revenue Tracker</b>\n\n{E_CAL} <b>Today's Sales:</b> ₹{history.get(t_str, 0)}\n{E_WAIT} <b>Yesterday's Sales:</b> ₹{history.get(y_str, 0)}\n{E_CAL} <b>Last 30 Days:</b> ₹{l_30}\n\n{E_CROWN} <b>Total Lifetime Sales:</b> ₹{config.get('total_sales_inr', 0)}</i>"
        await api_send(message.chat.id, text)
    elif cmd == "giveprem":
        t, d = message.command[1], int(message.command[2])
        u = await get_user(t); cur = time.time()
        nex = (u.get("premium_expiry", 0) + (d * 86400)) if u.get("premium_expiry", 0) > cur else (cur + (d * 86400))
        await users_col.update_one({"_id": t}, {"$set": {"premium_expiry": nex}})
        await api_send(message.chat.id, f"{E_CHK} <i>VIP Access granted to user {t}.</i>")
    elif cmd == "removeprem":
        await users_col.update_one({"_id": message.command[1]}, {"$set": {"premium_expiry": 0}})
        await api_send(message.chat.id, f"{E_CHK} <i>VIP Access revoked.</i>")

async def shared_admin_cmds(client, message):
    if message.from_user.id not in ADMINS: return
    cmd = message.command[0]
    if cmd == "stats":
        t_u = await users_col.count_documents({})
        await api_send(message.chat.id, f"{E_STAT} <i><b>Platform Statistics:</b>\nTotal Registered Users: {t_u}</i>")
    elif cmd == "checkuser":
        u = await get_user(message.command[1]); is_p = "Yes" if u.get('premium_expiry', 0) > time.time() else "No"
        await api_send(message.chat.id, f"{E_PROF} <i>User: <code>{u['_id']}</code>\nPremium: {is_p}\nDMs Sent: {u.get('total_dms', 0)}\nSessions: {len(u.get('sessions', []))}</i>")
    elif cmd == "clearsession":
        await users_col.update_one({"_id": message.command[1]}, {"$set": {"sessions": []}})
        await api_send(message.chat.id, f"{E_CHK} <i>Sessions wiped for specified user.</i>")
    elif cmd == "banuser":
        await users_col.update_one({"_id": message.command[1]}, {"$set": {"banned": True}})
        await api_send(message.chat.id, f"{E_CHK} <i>User account suspended.</i>")
    elif cmd == "unbanuser":
        await users_col.update_one({"_id": message.command[1]}, {"$set": {"banned": False}})
        await api_send(message.chat.id, f"{E_CHK} <i>User account restored.</i>")
    elif cmd == "broadcast":
        if not message.reply_to_message: return await api_send(message.chat.id, f"{E_WRN} <i>Reply to any message with <code>/broadcast</code></i>")
        c = 0
        status_msg = await api_send(message.chat.id, f"{E_SYNC} <i>Broadcasting in progress...</i>")
        async for u in users_col.find({}):
            try:
                await message.reply_to_message.copy(int(u["_id"]))
                c += 1
                await asyncio.sleep(0.05)
            except: pass
        await api_edit(status_msg.chat.id, status_msg.id, f"{E_CHK} <i><b>Broadcast Completed!</b> Sent to {c} users.</i>")

@bot.on_callback_query()
async def cb_handler(client, query: CallbackQuery):
    state = {"done": False}
    real_answer = query.answer

    async def smart_answer(text=None, show_alert=False, *args, **kwargs):
        if state["done"]:
            return None
        state["done"] = True
        try:
            return await real_answer(text, show_alert=show_alert)
        except Exception:
            return None

    query.answer = smart_answer

    async def _fallback():
        await asyncio.sleep(2)
        await smart_answer()

    timer = asyncio.create_task(_fallback())
    try:
        return await _cb_handler_inner(client, query)
    finally:
        timer.cancel()
        await smart_answer()

async def _cb_handler_inner(client, query: CallbackQuery):
    user_id = str(query.message.chat.id); data = query.data; config = await settings_col.find_one({"_id": "config"})

    # ================= 🎛️ ADMIN CALLBACK ROUTES =================
    if data.startswith("adm_"):
        if int(query.from_user.id) not in ADMINS:
            return await query.answer("Access Denied: Admins Only.", show_alert=True)

        if data == "adm_home":
            text, kb = await get_admin_dashboard(config)
            return await safe_edit(query, text, kb)

        elif data == "adm_close":
            return await query.message.delete()

        elif data == "adm_child_bots":
            cbots = config.get("child_bots", {})
            if not cbots:
                text = f"{E_START} <i><b>Child-Bot Cloner Manager</b>\n\nNo child bots cloned yet. Users can clone bots from the <b>Create Own Bot</b> button.</i>"
                btn = {"inline_keyboard": [[ibtn("Back to Dashboard", "adm_home", style="danger")]]}
                return await safe_edit(query, text, kb=btn)
            text = f"{E_START} <i><b>Active Child Bots ({len(cbots)}):</b>\n\n"
            rows = []
            for bid, binfo in cbots.items():
                uname = binfo.get("username", bid)
                own = binfo.get("owner_id", "?")
                text += f"• @{html.escape(str(uname))} (Owner: <code>{own}</code>)\n"
                rows.append([ibtn(f"Stop @{uname}", f"adm_delbot_{bid}", style="danger")])
            text += "</i>"
            rows.append([ibtn("Back to Dashboard", "adm_home", style="primary")])
            return await safe_edit(query, text, kb={"inline_keyboard": rows})

        elif data.startswith("adm_delbot_"):
            bid = data.replace("adm_delbot_", "")
            cbots = dict(config.get("child_bots", {}))
            if bid in cbots:
                cbots.pop(bid)
                await settings_col.update_one({"_id": "config"}, {"$set": {"child_bots": cbots}})
                await stop_child_bot_instance(bid)
                await query.answer("Child bot stopped and removed.", show_alert=True)
            config = await settings_col.find_one({"_id": "config"})
            text, kb = await get_admin_dashboard(config)
            return await safe_edit(query, text, kb)

        elif data == "adm_create_promo":
            USER_STATES[user_id] = {"state": "ADM_WAIT_CREATE_PROMO"}
            prompt = (
                f"{E_GIFT} <b>Create Redeem Code</b>\n\n"
                "Send the code name and number of days in this format:\n"
                "<code>EIZEN 100</code>\n\n"
                "The user who redeems it will get that many days of Premium. "
                "Use /cancel to stop."
            )
            btn = {"inline_keyboard": [[ibtn("Cancel", "adm_cancel", style="danger", icon=BTN_EMOJIS["cross"])]]}
            return await safe_edit(query, prompt, kb=btn)

        elif data == "adm_stats":
            t_u = await users_col.count_documents({})
            g_d = config.get("global_dms", 0)
            text = f"""{E_STAT} <i><b>Platform Statistics Overview</b>\n\n{E_PROF} <b>Total Users in Database:</b> <code>{t_u}</code>\n{E_START} <b>Global Lifetime DMs:</b> <code>{g_d}</code>\n{E_ACT} <b>Concurrent Live Campaigns:</b> <code>{len(ACTIVE_TASKS)}</code></i>"""
            btn = {"inline_keyboard": [[ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])]]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_sales":
            history = config.get("sales_history", {})
            t_str = get_ist_str("%Y-%m-%d"); y_str = time.strftime("%Y-%m-%d", time.gmtime(time.time() - 86400 + 19800))
            l_30 = sum(history.get(time.strftime("%Y-%m-%d", time.gmtime(time.time() - (i * 86400) + 19800)), 0) for i in range(30))
            text = f"""{E_MONEY} <i><b>Sales & Revenue Insights</b>\n\n{E_CAL} <b>Today's Revenue:</b> ₹{history.get(t_str, 0)}\n{E_WAIT} <b>Yesterday's Revenue:</b> ₹{history.get(y_str, 0)}\n{E_CAL} <b>Last 30 Days:</b> ₹{l_30}\n━━━━━━━━━━━━━━━━━━━━\n{E_CROWN} <b>Total Gross Sales:</b> ₹{config.get('total_sales_inr', 0)}</i>"""
            btn = {"inline_keyboard": [[ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])]]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_ongoing":
            if not ACTIVE_TASKS:
                text = f"{E_CHK} <i><b>No active tasks are running at this time.</b></i>"
            else:
                text = f"{E_SYNC} <i><b>Active Marketing Processes:</b>\n\n"
                for uid, t in ACTIVE_TASKS.items():
                    text += f"{E_PROF} <b>User:</b> <code>{uid}</code>\n{E_TRI} <b>Target:</b> {t['target']}\n{E_STAT} <b>Progress:</b> {t['sent']} / {t['limit']}\nStatus: {t.get('status','running')}\n\n"
                text += "</i>"
            btn = {"inline_keyboard": [
                [ibtn("Refresh View", "adm_ongoing", style="success", icon=BTN_EMOJIS["refresh"])],
                [ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])]
            ]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_toggle_maint":
            current = config.get("maintenance", False)
            await settings_col.update_one({"_id": "config"}, {"$set": {"maintenance": not current}})
            config["maintenance"] = not current
            text, kb = await get_admin_dashboard(config)
            return await safe_edit(query, text, kb)

        elif data == "adm_cat_pay":
            rzp_on = str(config.get("razorpay_key", "none")).lower() not in ("none", "not_set", "")
            text = f"""{E_MONEY} <i><b>Payment Gateways (Manual + Instant Auto-Pay)</b>\n\n{E_DOT} <b>UPI ID (Manual):</b> <code>{config.get('upi_manual', 'Not Set')}</code>\n{E_MONEY} <b>UPI QR:</b> {'Set' if str(config.get('qr_manual', 'none')).lower() not in ['none', 'not_set', 'null', ''] else 'Not Set'}\n{E_ACT} <b>Instant Auto-Pay (Razorpay):</b> {'🟢 Enabled' if rzp_on else '🔴 Not Set'}\n\nSet Razorpay Key for 3-second instant VIP activation without manual approval.</i>"""
            btn = {"inline_keyboard": [
                [ibtn("Set UPI ID", "adm_ask_manual", style="primary", icon=BTN_EMOJIS["money"]), ibtn("Upload UPI QR", "adm_ask_manualqr", style="primary", icon=BTN_EMOJIS["setting"])],
                [ibtn("⚡ Set Razorpay Auto-Pay", "adm_ask_rzp", style="success")],
                [ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])]
            ]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_cat_price":
            text = f"""{E_DIA} <i><b>Subscription Pricing Architecture</b>\n\n<b>1 Day Access:</b> ₹{config.get('price_1d_inr')}\n<b>3 Days Access:</b> ₹{config.get('price_3d_inr')}\n<b>7 Days Access:</b> ₹{config.get('price_7d_inr')}\n<b>1 Month Access:</b> ₹{config.get('price_1m_inr')}\n\nSelect a plan to edit its pricing:</i>"""
            btn = {"inline_keyboard": [
                [ibtn("Edit 1 Day Plan", "adm_ask_p_1d", style="primary", icon=BTN_EMOJIS["diamond"]), ibtn("Edit 3 Days Plan", "adm_ask_p_3d", style="primary", icon=BTN_EMOJIS["diamond"])],
                [ibtn("Edit 7 Days Plan", "adm_ask_p_7d", style="success", icon=BTN_EMOJIS["diamond"]), ibtn("Edit 1 Month Plan", "adm_ask_p_1m", style="success", icon=BTN_EMOJIS["crown"])],
                [ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])]
            ]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_cat_channels":
            fsubs = config.get("fsub_channels", [])
            fsub_text = ""
            if not fsubs:
                fsub_text = "<i>No subscription channels added yet.</i>\n"
            else:
                for idx, c in enumerate(fsubs):
                    fsub_text += f"<i><b>{idx+1}.</b> {'🌐' if c.get('public') else ('🔒 [Request]' if c.get('request') else '🔒')} {html.escape(c.get('title','Channel'))} (<code>{c.get('id')}</code>)</i>\n"

            text = f"""{E_GLOBE} <i><b>Subscription Channels & Routing Setup</b>\n\n<b>Active Force-Sub Channels ({len(fsubs)}):</b>\n{fsub_text}\n<b>System Routes:</b>\n• <b>Mandatory Request ID:</b> <code>{config.get('reqall_id')}</code>\n• <b>Free Target Channel:</b> <code>{config.get('free_channel_id')}</code>\n• <b>Order Log Channel:</b> <code>{config.get('log_channel')}</code>\n• <b>Success Log Channel:</b> <code>{config.get('success_log_channel')}</code>\n• <b>Daily Leaderboard:</b> <code>{config.get('leaderboard_channel')}</code>\n\nSelect an action below:</i>"""

            btn = {"inline_keyboard": [
                [ibtn("➕ Add New Channel", "adm_add_channel", style="success", icon=BTN_EMOJIS["add"]), ibtn("🗑️ Remove Channels", "adm_manage_channels", style="danger", icon=BTN_EMOJIS["cross"])],
                [ibtn("Mandatory Request", "adm_ask_reqall", style="primary", icon=BTN_EMOJIS["shield"]), ibtn("Free Target Channel", "adm_ask_freech", style="primary", icon=BTN_EMOJIS["gift"])],
                [ibtn("Order Log Channel", "adm_ask_logch", style="primary", icon=BTN_EMOJIS["stats"]), ibtn("Success Log Channel", "adm_ask_succlog", style="primary", icon=BTN_EMOJIS["tick"])],
                [ibtn("Daily Leaderboard", "adm_ask_ldbch", style="primary", icon=BTN_EMOJIS["crown"])],
                [ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])]
            ]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_add_channel":
            USER_STATES.pop(user_id, None)
            text = f"{E_ADD} <i><b>Add Force-Join Channel</b>\n\nChannel ka type chuno. Dono me bot channel ko verify karke hi add karta hai.</i>"
            btn = {"inline_keyboard": [
                [ibtn("🌐 Add Public Channel", "adm_add_public", style="success"), ibtn("🔒 Add Private Channel", "adm_add_private", style="success")],
                [ibtn("🔍 Verify All Channels", "adm_verify_channels", style="primary")],
                [ibtn("Back", "adm_cat_channels", style="danger")]
            ]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_add_public":
            USER_STATES[user_id] = {"state": "ADM_WAIT_ADD_CHANNEL", "mode": "public"}
            text = f"{E_ADD} <i><b>🌐 Add Public Channel</b>\n\nBhejo:\n• <code>@mychannel</code>\n• ya <code>https://t.me/mychannel</code>\n• ya channel ka koi post forward karo\n\n⚠️ Bot ko channel me <b>Admin</b> banao, warna members verify nahi honge.</i>"
            return await safe_edit(query, text, kb={"inline_keyboard": [[ibtn("Cancel", "adm_add_channel", style="danger", icon=BTN_EMOJIS["cross"])]]})

        elif data == "adm_add_private":
            USER_STATES[user_id] = {"state": "ADM_WAIT_ADD_CHANNEL", "mode": "private"}
            text = f"{E_ADD} <i><b>🔒 Add Private Channel (Join Request Link)</b>\n\nKoi ek tarika chuno:\n• Channel ka koi post <b>forward</b> karo - bot khud <b>join-request link</b> bana dega\n• Channel ID bhejo: <code>-1001234567890</code>\n• ID + apna join-request link bhejo: <code>-1001234567890 https://t.me/+AbCdEf</code>\n\n⚠️ Bot ko channel me <b>Admin</b> banao (<b>Invite Users via Link</b> permission ke saath).</i>"
            return await safe_edit(query, text, kb={"inline_keyboard": [[ibtn("Cancel", "adm_add_channel", style="danger", icon=BTN_EMOJIS["cross"])]]})

        elif data == "adm_verify_channels":
            fsubs = config.get("fsub_channels", [])
            if not fsubs:
                return await query.answer("Koi channel add nahi hai!", show_alert=True)
            out = f"{E_GLOBE} <i><b>Channel Verification Report</b></i>\n"
            results = await asyncio.gather(*[verify_fsub_entry(c) for c in fsubs], return_exceptions=True)
            for idx, (c, res) in enumerate(zip(fsubs, results)):
                if isinstance(res, Exception):
                    ok, lines = False, [f"❌ Check fail: {html.escape(str(res)[:60])}"]
                else:
                    ok, lines = res
                out += f"\n<b>{idx+1}. {'✅' if ok else '⚠️'} {html.escape(str(c.get('title', 'Channel')))}</b>\n<i>" + "\n".join(lines) + "</i>\n"
            if len(out) > 3900:
                out = out[:3900] + "\n…"
            btn = {"inline_keyboard": [[ibtn("Refresh View", "adm_verify_channels", style="success")], [ibtn("Back", "adm_cat_channels", style="danger")]]}
            return await safe_edit(query, out, kb=btn)

        elif data == "adm_manage_channels":
            fsubs = config.get("fsub_channels", [])
            if not fsubs:
                return await query.answer("No channels available to remove!", show_alert=True)
            btn_rows = []
            for idx, ch in enumerate(fsubs):
                title = ch.get("title", f"Channel {idx+1}")[:20]
                btn_rows.append([ibtn(f"Remove: {title}", f"adm_delch_{idx}", style="danger", icon=BTN_EMOJIS["cross"])])
            btn_rows.append([ibtn("Back", "adm_cat_channels", style="primary", icon=BTN_EMOJIS["cross"])])
            text = f"{E_GLOBE} <i><b>Manage Channels:</b>\nClick on any channel below to remove it from verification:</i>"
            return await safe_edit(query, text, {"inline_keyboard": btn_rows})

        elif data.startswith("adm_delch_"):
            idx = int(data.split("_")[2])
            fsubs = config.get("fsub_channels", [])
            if 0 <= idx < len(fsubs):
                removed = fsubs.pop(idx)
                await settings_col.update_one({"_id": "config"}, {"$set": {"fsub_channels": fsubs}})
                await query.answer(f"Channel '{removed.get('title')}' removed.", show_alert=True)
            config = await settings_col.find_one({"_id": "config"})
            text, kb = await get_admin_dashboard(config)
            return await safe_edit(query, text, kb)

        elif data == "adm_start_photo":
            USER_STATES.pop(user_id, None)
            text, kb = start_photo_menu(config)
            return await safe_edit(query, text, kb)

        elif data == "adm_set_start_photo":
            USER_STATES[user_id] = {"state": "ADM_WAIT_START_PHOTO"}
            text = f"{E_GIFT} <i><b>Set Start Photo</b>\n\nAb wo <b>photo</b> bhejo jo /start par dikhani hai.</i>"
            btn = {"inline_keyboard": [[ibtn("Cancel", "adm_start_photo", style="danger", icon=BTN_EMOJIS["cross"])]]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_preview_start_photo":
            if not get_start_photo(config):
                return await query.answer("Koi start photo set nahi hai!", show_alert=True)
            await send_home(user_id, html.escape(query.from_user.first_name or "Admin"), config)
            return await query.answer("Preview bhej diya.")

        elif data == "adm_remove_start_photo":
            await settings_col.update_one({"_id": "config"}, {"$set": {"start_photo": "none"}})
            config = await settings_col.find_one({"_id": "config"})
            text, kb = start_photo_menu(config)
            return await safe_edit(query, text, kb)

        elif data == "adm_cat_limits":
            text = f"""{E_ADM} <i><b>Operational Parameters & Throttling</b>\n\n{E_GIFT} <b>Free Trial DM Allowance:</b> <code>{config.get('free_trial_limit')}</code>\n{E_WAIT} <b>Message Sending Delay:</b> <code>{config.get('msg_delay')}s</code>\n{E_MED} <b>Leaderboard Scheduled Hour:</b> <code>{config.get('ldb_time')}:00 IST</code>\n{E_MONEY} <b>Referral Bonus Reward:</b> <code>{config.get('ref_bonus')} DMs</code>\n{E_PROF} <b>Free Target Member Cap:</b> <code>{config.get('free_req_limit')}</code>\n\nSelect a parameter to modify:</i>"""
            btn = {"inline_keyboard": [
                [ibtn("Set Free Trial Allowance", "adm_ask_freetrial", style="success", icon=BTN_EMOJIS["gift"]), ibtn("Set Sending Delay", "adm_ask_delay", style="primary", icon=BTN_EMOJIS["wait"])],
                [ibtn("Set Leaderboard Schedule", "adm_ask_ldbtime", style="primary", icon=BTN_EMOJIS["cal"]), ibtn("Set Referral Bonus", "adm_ask_refbonus", style="success", icon=BTN_EMOJIS["add"])],
                [ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])]
            ]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_cat_users":
            text = f"""{E_PROF} <i><b>User Management & Authorization</b>\n\nInspect user records, grant or revoke VIP access, clear stored sessions, or issue suspensions directly.</i>"""
            btn = {"inline_keyboard": [
                [ibtn("Inspect User Record", "adm_ask_checkuser", style="primary", icon=BTN_EMOJIS["user"]), ibtn("Wipe User Sessions", "adm_ask_clearsess", style="danger", icon=BTN_EMOJIS["cross"])],
                [ibtn("Grant VIP Access", "adm_ask_giveprem", style="success", icon=BTN_EMOJIS["crown"]), ibtn("Revoke VIP Access", "adm_ask_remprem", style="danger", icon=BTN_EMOJIS["ban"])],
                [ibtn("Suspend User", "adm_ask_banuser", style="danger", icon=BTN_EMOJIS["ban"]), ibtn("Reactivate User", "adm_ask_unbanuser", style="success", icon=BTN_EMOJIS["tick"])],
                [ibtn("Back to Dashboard", "adm_home", style="danger", icon=BTN_EMOJIS["cross"])]
            ]}
            return await safe_edit(query, text, kb=btn)

        elif data == "adm_broadcast":
            USER_STATES[user_id] = {"state": "ADM_WAITING_BROADCAST"}
            return await safe_edit(query, f"{E_GLOBE} <i><b>Create Broadcast Announcement:</b>\n\nPlease send or forward any message (Text, Media, Caption, etc.) you wish to broadcast to all registered bot users.</i>", {"inline_keyboard": [[ibtn("Cancel", "adm_cancel", style="danger", icon=BTN_EMOJIS["cross"])]]})

        elif data.startswith("adm_ask_"):
            action = data.replace("adm_ask_", "")
            USER_STATES[user_id] = {"state": f"ADM_WAIT_{action.upper()}"}
            prompts = {
                "manual": f"{E_TRI} <i>Please provide the new <b>UPI ID</b> (e.g. <code>name@upi</code>):</i>",
                "manualqr": f"{E_TRI} <i><b>Send a photo</b> of the UPI QR Code (or send <code>none</code> to remove):</i>",
                "rzp": f"{E_ACT} <i>Send your <b>Razorpay Key</b> in format:\n<code>rzp_live_XXXXX:YYYYYYYYYY</code>\n(or send <code>none</code> to disable Instant Auto-Pay):</i>",
                "aikey": f"{E_ADM} <i>Send global <b>Groq / OpenAI API Key</b> (e.g. <code>gsk_...</code>) for AI Auto-Reply (or <code>none</code> to disable):</i>",
                "p_1d": f"{E_TRI} <i>Provide <b>1 Day Plan Price</b> in INR (e.g. <code>25</code>):</i>",
                "p_3d": f"{E_TRI} <i>Provide <b>3 Days Plan Price</b> in INR (e.g. <code>60</code>):</i>",
                "p_7d": f"{E_TRI} <i>Provide <b>7 Days Plan Price</b> in INR (e.g. <code>120</code>):</i>",
                "p_1m": f"{E_TRI} <i>Provide <b>1 Month Plan Price</b> in INR (e.g. <code>350</code>):</i>",
                "reqall": f"{E_TRI} <i>Provide Mandatory Request channel: <code>Chat_ID Invite_Link</code> (or <code>none</code>):</i>",
                "freech": f"{E_TRI} <i>Provide Free Target channel: <code>Chat_ID Invite_Link</code>:</i>",
                "logch": f"{E_TRI} <i>Provide Order Log Channel ID (e.g. <code>-100...</code>):</i>",
                "succlog": f"{E_TRI} <i>Provide Success Log Channel ID (e.g. <code>-100...</code>):</i>",
                "ldbch": f"{E_TRI} <i>Provide Daily Leaderboard Channel ID (e.g. <code>-100...</code>):</i>",
                "freetrial": f"{E_TRI} <i>Enter new Free Trial DM limit (e.g. <code>100</code>):</i>",
                "delay": f"{E_TRI} <i>Enter message delay interval in seconds (e.g. <code>0</code> or <code>1</code>):</i>",
                "ldbtime": f"{E_TRI} <i>Enter Leaderboard Posting Hour (0-23 in IST):</i>",
                "refbonus": f"{E_TRI} <i>Enter bonus DMs awarded per referral (e.g. <code>50</code>):</i>",
                "checkuser": f"{E_TRI} <i>Enter the Telegram User ID to inspect:</i>",
                "clearsess": f"{E_TRI} <i>Enter the Telegram User ID whose sessions you wish to wipe:</i>",
                "giveprem": f"{E_TRI} <i>Enter User ID and duration: <code>User_ID Days</code> (e.g. <code>12345678 30</code>):</i>",
                "remprem": f"{E_TRI} <i>Enter the User ID to revoke VIP access:</i>",
                "banuser": f"{E_TRI} <i>Enter the User ID to suspend:</i>",
                "unbanuser": f"{E_TRI} <i>Enter the User ID to reactivate:</i>"
            }
            prompt_text = prompts.get(action, f"{E_TRI} <i>Please provide the updated parameter:</i>")
            btn = {"inline_keyboard": [[ibtn("Cancel", "adm_cancel", style="danger", icon=BTN_EMOJIS["cross"])]]}
            return await safe_edit(query, prompt_text, kb=btn)

        elif data == "adm_cancel":
            USER_STATES.pop(user_id, None)
            text, kb = await get_admin_dashboard(config)
            return await safe_edit(query, text, kb)

    # ================= ACCESS GATE =================
    if int(query.from_user.id) not in ADMINS and data != "check_join":
        gate_user = await get_user(user_id)
        if gate_user.get("banned"):
            return await query.answer("🚫 You are banned from using this bot.", show_alert=True)
        if config.get("maintenance"):
            return await query.answer("🛠 Bot is under maintenance. Please try later.", show_alert=True)
        gate_ok, _gate_missing = await check_force_join(user_id)
        if not gate_ok:
            return await query.answer("⚠️ Pehle sabhi channels join karo, phir /start dabao.", show_alert=True)

    # ================= USER CALLBACK ROUTES =================
    if data == "coming_soon": pass

    elif data == "cloner_menu":
        cbots = config.get("child_bots", {})
        my_bots = [b for b in cbots.values() if str(b.get("owner_id")) == user_id]
        text = (
            f"{E_START} <b>Create Your Own White-Label Bot</b>\n\n"
            "Launch your own branded Telegram DMS bot in 5 seconds!\n"
            f"• <b>Your Active Clones:</b> <code>{len(my_bots)}</code>\n\n"
            "1. Open @BotFather & create a new bot\n"
            "2. Copy the <b>HTTP API Token</b>\n"
            "3. Click <b>Deploy Clone Now</b> below & paste it!"
        )
        btn = {"inline_keyboard": [
            [ibtn("🚀 Deploy Clone Now", "cloner_add", style="success")],
            [ibtn("💎 Custom Full-Code Bot", url="https://t.me/TGNOWAIZEN?text=AIZEN%20BHAI%20MUJHE%20APKA%20DMS%20BOT%20BANWANA%20HAI", style="primary")],
            [ibtn("Back to Menu", "back_home", style="danger")]
        ]}
        return await safe_edit(query, text, kb=btn)

    elif data == "cloner_add":
        USER_STATES[user_id] = {"state": "WAITING_CLONE_TOKEN"}
        return await safe_edit(query, f"{E_START} <b>Paste Your @BotFather Token:</b>\n\nExample: <code>7123456789:AAF_xxxxx...</code>", {"inline_keyboard": [[ibtn("Cancel", "cloner_menu", style="danger")]]})

    elif data == "link_tracker_menu":
        bot_me = await client.get_me()
        tlinks = config.get("tracked_links", {})
        mine = [(c, d) for c, d in tlinks.items() if str(d.get("owner_id")) == user_id]
        lines = ""
        for code, d in mine[-5:]:
            t_url = f"https://t.me/{bot_me.username}?start=trk_{code}"
            clicks = d.get("clicks", 0)
            uniq = len(d.get("unique_users", []))
            lines += f"\n🔗 <b>{html.escape(d.get('title', 'Link')[:20])}</b> — <b>{clicks}</b> clicks ({uniq} unique)\n<code>{t_url}</code>\n"
        if not lines:
            lines = "\n<i>No tracked links created yet.</i>\n"
        text = f"{E_STAT} <b>Live Link Click-Tracker</b>\n\nWrap any link to track how many people click it inside your Mass DMs:{lines}"
        btn = {"inline_keyboard": [
            [ibtn("➕ Create Tracked Link", "trk_create", style="success")],
            [ibtn("🔄 Refresh Stats", "link_tracker_menu", style="primary")],
            [ibtn("Back to Menu", "back_home", style="danger")]
        ]}
        return await safe_edit(query, text, kb=btn)

    elif data == "trk_create":
        USER_STATES[user_id] = {"state": "WAITING_TRACK_URL"}
        return await safe_edit(query, f"{E_LNK} <b>Create Tracked Link</b>\n\nSend the destination URL you want to track (e.g. <code>https://t.me/yourchannel</code> or any website):", {"inline_keyboard": [[ibtn("Cancel", "link_tracker_menu", style="danger")]]})

    elif data == "promo_redeem":
        USER_STATES[user_id] = {"state": "WAITING_PROMO_CODE"}
        return await safe_edit(query, f"{E_GIFT} <b>Redeem Promo Code</b>\n\nEnter your promo code below. A valid code activates VIP Premium on your account for the number of days it carries.", {"inline_keyboard": [[ibtn("Cancel", "back_home", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "check_join":
        joined, not_joined_list = await check_force_join(user_id)
        if not joined:
            text, kb = build_fsub_prompt(not_joined_list)
            try: await api_edit(user_id, query.message.id, text, kb)
            except Exception: pass
            return await query.answer("❌ Abhi sabhi channels join nahi kiye! Join karke dobara check karo.", show_alert=True)

        first_name = html.escape(query.from_user.first_name if query.from_user else "User")
        try: await query.message.delete()
        except Exception: pass
        await send_home(user_id, first_name, config)

    elif data == "scrape_group":
        USER_STATES[user_id] = {"state": "WAITING_SCRAPE_LINK"}
        await safe_edit(query, f"{E_PROF} <i><b>Comment & Hidden-Member Scraper</b>\n\nSend any Public/Private Group or Channel link/username.\nExample: <code>@PublicGroup</code> or <code>https://t.me/+invite</code>\n\nExtracts visible members + recent 1,500 commenters/active users!</i>", {"inline_keyboard": [[ibtn("Cancel", "back_home", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "get_id_menu":
        USER_STATES.pop(user_id, None)
        await safe_edit(query, f"{E_ID} <b>Get Telegram ID</b>\n\nChoose what you want to find:", {"inline_keyboard": [
            [ibtn("👤 User ID", "getid_user", style="primary")],
            [ibtn("📢 Channel / Group ID", "getid_chat", style="success")],
            [ibtn("Back to Menu", "back_home", style="danger", icon=BTN_EMOJIS["cross"])],
        ]})

    elif data == "getid_user":
        USER_STATES[user_id] = {"state": "WAITING_GETID_USER"}
        await safe_edit(query, f"{E_ID} <b>Find User ID</b>\n\nSend the user's <b>@username</b> (or t.me link), or <b>forward any message</b> from that user.", {"inline_keyboard": [[ibtn("Cancel", "get_id_menu", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "getid_chat":
        USER_STATES[user_id] = {"state": "WAITING_GETID_CHAT"}
        await safe_edit(query, f"{E_ID} <b>Find Channel / Group ID</b>\n\nSend the <b>@username</b> or <b>t.me link</b>, or <b>forward any message</b> from that channel.", {"inline_keyboard": [[ibtn("Cancel", "get_id_menu", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "invite_earn":
        bot_info = await client.get_me()
        u = await get_user(user_id)
        bonus = int(config.get("ref_bonus") or 50)
        invite_link = f"https://t.me/{bot_info.username}?start={user_id}"
        text = f"{E_GIFT} <i><b>Invite & Earn Rewards</b>\n\nEarn <b>+{bonus} Bonus DMs</b> for every friend who starts the bot with your link!\n\n👥 <b>Total Invites:</b> {u.get('referrals', 0)}\n🎁 <b>Bonus DMs Earned:</b> {u.get('bonus_dms', 0)}\n\n{E_LNK} <b>Your Referral Link:</b>\n<code>{invite_link}</code></i>"
        btn = {"inline_keyboard": [[ibtn("Back", "back_home", style="danger", icon=BTN_EMOJIS["cross"])]]}
        await safe_edit(query, text, kb=btn)

    elif data == "my_account":
        has_prem = await is_premium(user_id); u = await get_user(user_id)
        if has_prem:
            exp_str = get_ist_ts_str(u['premium_expiry'])
            status = f"{E_DIA} <i>VIP Premium\n{E_CAL} <b>Expires:</b> {exp_str}</i>"
        else: status = f"{E_WAIT} <i>Free Tier</i>"

        text = f"{E_PROF} <i><b>User Account Details:</b>\n\n{E_ID} <b>Account ID:</b> <code>{user_id}</code>\n{E_SHD} <b>Plan Status:</b> {status}\n{E_ACT} <b>Active Sessions:</b> {len(u.get('sessions', []))}\n{E_GIFT} <b>Bonus DMs:</b> {u.get('bonus_dms', 0)}\n{E_STAT} <b>Total Sent Messages:</b> {u.get('total_dms', 0)}</i>"
        btn = {"inline_keyboard": [[ibtn("Reset DM History", "reset_history", style="danger", icon=BTN_EMOJIS["cross"])], [ibtn("Back to Menu", "back_home", style="primary", icon=BTN_EMOJIS["home"])]]}
        await safe_edit(query, text, kb=btn)

    elif data == "reset_history":
        await users_col.update_one({"_id": user_id}, {"$set": {"messaged_users": {}}})
        await query.answer("✅ Duplicate DM history cleared!", show_alert=True)

    elif data == "remove_session":
        await stop_auto_reply_sessions(user_id)
        await users_col.update_one({"_id": user_id}, {"$set": {"sessions": [], "auto_reply_enabled": False}})
        await safe_edit(query, f"{E_CHK} <i><b>All active Telegram sessions cleared successfully!</b></i>", {"inline_keyboard": [[ibtn("Back to Menu", "back_home", style="primary", icon=BTN_EMOJIS["home"])]]})

    elif data == "buy_premium":
        text = f"{E_PREM} <i><b>VIP Subscription Plans</b>\n\n<b>1 Day Access:</b> ₹{config.get('price_1d_inr')}\n<b>3 Days Access:</b> ₹{config.get('price_3d_inr')}\n<b>7 Days Access:</b> ₹{config.get('price_7d_inr')}\n<b>1 Month Access:</b> ₹{config.get('price_1m_inr')}\n\nSelect a plan to proceed:</i>"
        btn = {"inline_keyboard": [[ibtn("1 Day Plan", "plan_1", style="primary", icon=BTN_EMOJIS["diamond"]), ibtn("3 Days Plan", "plan_3", style="primary", icon=BTN_EMOJIS["diamond"])], [ibtn("7 Days Plan", "plan_7", style="success", icon=BTN_EMOJIS["diamond"]), ibtn("1 Month Plan", "plan_30", style="success", icon=BTN_EMOJIS["crown"])], [ibtn("Back to Menu", "back_home", style="danger", icon=BTN_EMOJIS["cross"])]]}
        await safe_edit(query, text, kb=btn)

    elif data.startswith("plan_"):
        days = int(data.split("_")[1])
        price_inr = config.get(f"price_{days}d_inr") if days != 30 else config.get("price_1m_inr")
        rzp_on = str(config.get("razorpay_key", "none")).lower() not in ("none", "not_set", "")
        rows = []
        if rzp_on:
            rows.append([ibtn("⚡ Instant Auto-Pay (3s Activation)", f"pay_auto_{days}", style="success")])
        rows.append([ibtn("💵 Pay via UPI (Manual)", f"pay_manual_{days}", style="primary", icon=BTN_EMOJIS["money"])])
        rows.append([ibtn("Back to Plans", "buy_premium", style="danger", icon=BTN_EMOJIS["cross"])])
        text = f"{E_MONEY} <i><b>{days} Days Plan — ₹{price_inr}</b>\n\nChoose your preferred payment method below:</i>"
        await safe_edit(query, text, kb={"inline_keyboard": rows})

    elif data.startswith("pay_auto_"):
        days = int(data.split("_")[2])
        price_inr = config.get(f"price_{days}d_inr") if days != 30 else config.get("price_1m_inr")
        rzp_key = str(config.get("razorpay_key", "none"))
        plink_id, short_url, err = await create_razorpay_link(rzp_key, price_inr, user_id, days)
        if not short_url:
            return await query.answer(f"Gateway Error: {err}", show_alert=True)
        ord_id = secrets.token_hex(4).upper()
        PENDING_ORDERS[ord_id] = {"user_id": user_id, "days": days, "amount": float(price_inr), "plink_id": plink_id}
        text = f"{E_ACT} <i><b>Instant Auto-Pay ({days} Days — ₹{price_inr})</b>\n\n1. Click <b>Pay ₹{price_inr} Now</b> below.\n2. Complete UPI/Card payment.\n3. Tap <b>Verify Payment Now</b> — VIP activates in 3 seconds!</i>"
        btn = {"inline_keyboard": [
            [ibtn(f"⚡ Pay ₹{price_inr} Now", url=short_url, style="success")],
            [ibtn("✅ Verify Payment Now", f"chk_auto_{ord_id}", style="primary")],
            [ibtn("Back", f"plan_{days}", style="danger")]
        ]}
        await safe_edit(query, text, kb=btn)

    elif data.startswith("chk_auto_"):
        ord_id = data.replace("chk_auto_", "")
        order = PENDING_ORDERS.get(ord_id)
        if not order or order["user_id"] != user_id:
            return await query.answer("Order expired or already claimed.", show_alert=True)
        paid = await check_razorpay_link(str(config.get("razorpay_key", "none")), order["plink_id"])
        if not paid:
            return await query.answer("⏳ Payment not received yet! Complete payment first, then tap Verify.", show_alert=True)
        PENDING_ORDERS.pop(ord_id, None)
        days = order["days"]; amt = order["amount"]
        u = await get_user(user_id)
        nex = max(time.time(), u.get("premium_expiry", 0)) + (days * 86400)
        await users_col.update_one({"_id": user_id}, {"$set": {"premium_expiry": nex}})
        today_date = get_ist_str("%Y-%m-%d")
        amt_clean = int(amt) if float(amt).is_integer() else amt
        await settings_col.update_one({"_id": "config"}, {"$inc": {"total_sales_inr": amt_clean, f"sales_history.{today_date}": amt_clean}})
        try:
            await query.message.delete()
        except Exception:
            pass
        await api_send(
            user_id,
            f"{E_CHK} <i><b>Instant Payment Verified! ({days} Days)</b>\n\n{E_CROWN} <b>VIP Active Until:</b> {get_ist_ts_str(nex)}</i>",
            {"inline_keyboard": [[ibtn("🏠 Main Menu", "back_home", style="success")]]},
            effect_id=FIRE_EFFECT_ID
        )

    elif data.startswith("pay_"):
        parts = data.split("_"); days = int(parts[2])
        price_inr = config.get(f"price_{days}d_inr") if days != 30 else config.get("price_1m_inr")

        upi_id = str(config.get("upi_manual", "not_set"))
        if upi_id.lower() in ("not_set", "none", "null", ""):
            return await query.answer("UPI payment is not available right now. Please contact support.", show_alert=True)
        text = f"{E_MONEY} <i><b>UPI Payment ({days} Days):</b>\n\n1. Transfer exactly <b>₹{price_inr}</b> to:\n<code>{upi_id}</code>\n\n2. Click 'I Have Paid' and send the UTR & payment screenshot.\n\n3. Premium is activated after admin approval.</i>"
        btn = {"inline_keyboard": [[ibtn("I Have Paid", f"sub_man_{days}_{price_inr}", style="success", icon=BTN_EMOJIS["tick"])], [ibtn("Back", f"plan_{days}", style="danger", icon=BTN_EMOJIS["cross"])]]}
        qr_photo = config.get("qr_manual")

        await query.message.delete()
        if qr_photo and str(qr_photo).lower() not in ["not_set", "none", "null"] and len(str(qr_photo)) > 5:
            await api_send(user_id, text, kb=btn, photo=qr_photo)
        else:
            await api_send(user_id, text, kb=btn)

    elif data.startswith("sub_man_"):
        parts = data.split("_")
        days = int(parts[2]); price = parts[3]
        USER_STATES[user_id] = {"state": "WAITING_MANUAL_UTR", "days": days, "price": price}
        await query.message.delete()
        await api_send(user_id, f"{E_STAT} <i><b>Manual Verification (Step 1/2)</b>\n\nPlease send your <b>UTR Number / Transaction ID</b> first:</i>")

    elif data == "auto_reply_menu":
        return await show_auto_reply_menu(query, user_id)

    elif data == "auto_reply_mode_swap":
        u = await get_user(user_id)
        new_mode = "text" if u.get("auto_reply_mode", "text") == "ai" else "ai"
        await users_col.update_one({"_id": user_id}, {"$set": {"auto_reply_mode": new_mode}})
        await query.answer(f"Switched to {'AI Sales Closer' if new_mode == 'ai' else 'Static Text'}")
        return await show_auto_reply_menu(query, user_id)

    elif data == "auto_reply_toggle":
        u = await get_user(user_id)
        new_status = not bool(u.get("auto_reply_enabled", False))
        await users_col.update_one({"_id": user_id}, {"$set": {"auto_reply_enabled": new_status}})
        if new_status:
            active = await start_auto_reply_sessions(user_id)
            if active == 0:
                await users_col.update_one({"_id": user_id}, {"$set": {"auto_reply_enabled": False}})
                await query.answer("Add a Telegram account session first.", show_alert=True)
                return await show_auto_reply_menu(query, user_id)
        else:
            await stop_auto_reply_sessions(user_id)
        await query.answer("Auto Reply enabled" if new_status else "Auto Reply disabled")
        return await show_auto_reply_menu(query, user_id)

    elif data == "auto_reply_set":
        USER_STATES[user_id] = {"state": "WAITING_AUTO_REPLY_TEXT"}
        return await safe_edit(query, f"{E_STAT} <b>Set Static Auto Reply Message</b>\n\nSend the exact text reply message:", {"inline_keyboard": [[ibtn("Cancel", "auto_reply_menu", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "auto_reply_ai_prompt":
        USER_STATES[user_id] = {"state": "WAITING_AI_PROMPT"}
        return await safe_edit(query, f"{E_ADM} <b>Set AI Sales Closer Persona</b>\n\nDescribe how AI should talk & close deals:\n<i>Example: Tu mera store manager hai. VIP plan ₹120 ka hai. Hinglish me short reply kar aur deal close kar.</i>", {"inline_keyboard": [[ibtn("Cancel", "auto_reply_menu", style="danger")]]})

    elif data == "auto_reply_ai_key":
        USER_STATES[user_id] = {"state": "WAITING_AI_KEY"}
        return await safe_edit(query, f"{E_SHD} <b>Set AI API Key</b>\n\nSend your Groq / OpenAI API Key (e.g. <code>gsk_...</code>) or type <code>default</code> to use server key:", {"inline_keyboard": [[ibtn("Cancel", "auto_reply_menu", style="danger")]]})

    elif data == "add_session":
        USER_STATES[user_id] = {"state": "WAITING_PHONE"}
        text = f"{E_WAIT} <i><b>Session Account Generator</b>\nPlease enter your phone number with country code:\nExample: <code>+1234567890</code></i>"
        await safe_edit(query, text, {"inline_keyboard": [[ibtn("Cancel", "back_home", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "start_dm":
        u = await get_user(user_id)
        if not u.get("sessions"): return await safe_edit(query, f"{E_WRN} <i><b>No Connected Accounts!</b> Please add an account session first.</i>", {"inline_keyboard": [[ibtn("ADD SESSION", "add_session", style="success", icon=BTN_EMOJIS["add"])], [ibtn("Back", "back_home", style="danger", icon=BTN_EMOJIS["cross"])]]})
        has_prem = await is_premium(user_id) or int(user_id) in ADMINS
        rem_free, _tf = free_remaining(u, config)
        if not has_prem and rem_free <= 0: return await safe_edit(query, f"{E_WRN} <i><b>Trial Limit Reached!</b>\nYour free test allowance has ended. Please upgrade to VIP.</i>", {"inline_keyboard": [[ibtn("BUY PREMIUM", "buy_premium", style="success", icon=BTN_EMOJIS["diamond"])], [ibtn("Back", "back_home", style="danger", icon=BTN_EMOJIS["cross"])]]})

        custom_msg_type = u.get("custom_msg_type", "text")
        if custom_msg_type == "photo": msg_disp = "[Photo Message]"
        elif custom_msg_type == "forward_link": msg_disp = f"[Forward Link] {u.get('custom_msg')}"
        else: msg_disp = html.escape(u.get("custom_msg", "HELLO"))

        scraped_cnt = len(u.get("scraped_users", []))
        text = f"{E_PLAY} <i><b>Campaign Launch Terminal</b>\n\n{E_GLOBE} <b>Queued Content:</b>\n<code>{msg_disp}</code>\n\nChoose your audience or update your message below:</i>"
        btn = {"inline_keyboard": [
            [ibtn("Target Channel Join Requests", "tgt_own", style="primary", icon=BTN_EMOJIS["target"]), ibtn("Target Dialog DMs", "tgt_alt_dms", style="success", icon=BTN_EMOJIS["user"])],
            [ibtn(f"🧲 DM Scraped Users ({scraped_cnt})", "tgt_scraped", style="success"), ibtn("Target Admin Free Channel", "tgt_free", style="primary", icon=BTN_EMOJIS["target"])],
            [ibtn("Update Content", "set_msg", style="danger", icon=BTN_EMOJIS["setting"]), ibtn("Set Public Post", "set_fwd_msg", style="danger", icon=BTN_EMOJIS["globe"])],
            [ibtn("Back to Main Menu", "back_home", style="primary", icon=BTN_EMOJIS["home"])]
        ]}
        await safe_edit(query, text, btn)

    elif data == "tgt_scraped":
        u = await get_user(user_id)
        scraped = u.get("scraped_users", [])
        if not scraped:
            return await query.answer("No scraped users found! Use 'Scrape Group' first.", show_alert=True)
        sessions = u.get("sessions", [])
        USER_STATES[user_id] = {"is_free_ch": False, "link": "SCRAPED_USERS", "raw_link": "SCRAPED_USERS"}
        if len(sessions) <= 1:
            USER_STATES[user_id]["sess_idx"] = "all"
            USER_STATES[user_id]["state"] = "WAITING_LIMIT"
            await safe_edit(query, f"{E_STAT} <i><b>Scraped Pool: {len(scraped)} Users</b>\nHow many DMs would you like to send?</i>", {"inline_keyboard": [[ibtn("Cancel", "start_dm", style="danger")]]})
        else:
            btns = [[ibtn(f"Account {i+1}", f"selsess_{i}", style="primary")] for i in range(len(sessions))]
            btns.append([ibtn("Deploy All Accounts", "selsess_all", style="success")])
            btns.append([ibtn("Cancel", "start_dm", style="danger")])
            await safe_edit(query, f"{E_SYNC} <i>Select account to DM <b>{len(scraped)}</b> scraped users:</i>", {"inline_keyboard": btns})

    elif data == "set_msg":
        USER_STATES[user_id] = {"state": "WAITING_CUSTOM_MSG"}
        await safe_edit(query, f"{E_GLOBE} <i><b>Set Custom Campaign Message</b>\n\nPlease submit either <b>Text</b> or a <b>Photo with Caption</b>.</i>", {"inline_keyboard": [[ibtn("Cancel", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "set_fwd_msg":
        USER_STATES[user_id] = {"state": "WAITING_FWD_LINK"}
        prompt = f"{E_LNK} <i><b>Set Forwarded Campaign Post</b>\n\nYou may do ANY of the following:\n\n1️⃣ Send a <b>Public Post Link</b> (e.g. <code>https://t.me/channel/123</code>)\n2️⃣ <b>Forward any post</b> directly from a public channel here.\n3️⃣ Send standard <b>Text</b> or a <b>Photo</b>.</i>"
        await safe_edit(query, prompt, {"inline_keyboard": [[ibtn("Cancel", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "tgt_own":
        u = await get_user(user_id); saved_channels = u.get("saved_channels", []); text = f"{E_TRI} <i><b>Target Audience Selection</b>\n\nSelect a previously used channel from below, or add a new channel.</i>"
        btns = []
        for i, ch in enumerate(saved_channels):
            title = ch.get("title", "Saved Channel")[:25] + ".." if len(ch.get("title", "")) > 25 else ch.get("title", "Saved Channel")
            btns.append([ibtn(f"{title}", f"usech_{i}", style="primary", icon=BTN_EMOJIS["globe"])])
        btns.append([ibtn("Add New Target Channel", "add_new_ch", style="success", icon=BTN_EMOJIS["add"])])
        if saved_channels: btns.append([ibtn("Clear History", "clear_saved_ch", style="danger", icon=BTN_EMOJIS["cross"])])
        btns.append([ibtn("Back", "start_dm", style="primary", icon=BTN_EMOJIS["home"])])
        await safe_edit(query, text, {"inline_keyboard": btns})

    elif data == "clear_saved_ch":
        await users_col.update_one({"_id": user_id}, {"$set": {"saved_channels": []}})
        await safe_edit(query, f"{E_TRI} <i><b>Target Audience Selection</b>\n\nChannel history cleared.</i>", {"inline_keyboard": [[ibtn("Add New Target Channel", "add_new_ch", style="success", icon=BTN_EMOJIS["add"])], [ibtn("Back", "start_dm", style="primary", icon=BTN_EMOJIS["home"])]]})

    elif data == "add_new_ch":
        USER_STATES[user_id] = {"state": "WAITING_LINK", "is_free_ch": False}
        await safe_edit(query, f"{E_TRI} <i>Please provide your target channel invite link:\nExample: <code>https://t.me/+joinhash</code></i>", {"inline_keyboard": [[ibtn("Cancel", "tgt_own", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data == "tgt_alt_dms":
        u = await get_user(user_id)
        sessions = u.get('sessions', [])
        USER_STATES[user_id] = {"is_free_ch": False, "link": "ALT_DMS", "raw_link": "ALT_DMS"}

        if len(sessions) <= 1:
            USER_STATES[user_id]["sess_idx"] = "all"
            USER_STATES[user_id]["state"] = "WAITING_LIMIT"
            await safe_edit(query, f"{E_STAT} <i><b>How many DMs would you like to send?</b>\n(Please send a numeric amount)</i>", {"inline_keyboard": [[ibtn("Cancel", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])]]})
        else:
            text = f"{E_SYNC} <i><b>Multiple Accounts Detected!</b>\nSelect which account's active dialogs to target:</i>"
            btns = [[ibtn(f"Account {i+1}", f"selsess_{i}", style="primary", icon=BTN_EMOJIS["user"])] for i in range(len(sessions))]
            btns.append([ibtn("Target All Accounts", "selsess_all", style="success", icon=BTN_EMOJIS["tick"])])
            btns.append([ibtn("Cancel", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])])
            await safe_edit(query, text, {"inline_keyboard": btns})

    elif data.startswith("usech_"):
        u = await get_user(user_id); idx = int(data.split("_")[1]); saved_channels = u.get("saved_channels", [])
        if idx < len(saved_channels):
            USER_STATES[user_id] = {"is_free_ch": False}
            msg = await api_send(user_id, f"{E_SYNC} <i><b>Analyzing Channel & Tracking Requests...</b></i>")
            asyncio.create_task(check_and_show_stats(client, user_id, u, config, saved_channels[idx].get("link") or saved_channels[idx]["id"], msg, save_new=False))

    elif data == "tgt_free":
        u = await get_user(user_id)
        if config.get("free_channel_id", "none") == "none": return await query.answer("Admin has not configured a free target channel!", show_alert=True)
        USER_STATES[user_id] = {"is_free_ch": True}
        msg = await api_send(user_id, f"{E_SYNC} <i><b>Analyzing Free Target Channel...</b></i>")
        asyncio.create_task(check_and_show_stats(client, user_id, u, config, config.get("free_channel_link"), msg, save_new=False))

    elif data.startswith("selsess_"):
        USER_STATES[user_id]["sess_idx"] = data.split("_")[1]
        USER_STATES[user_id]["state"] = "WAITING_LIMIT"
        await safe_edit(query, f"{E_STAT} <i><b>How many DMs would you like to send?</b>\n(Please send a numeric amount)</i>", {"inline_keyboard": [[ibtn("Cancel", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])]]})

    elif data.startswith("flt_"):
        USER_STATES[user_id]["filter"] = data
        btn = {"inline_keyboard": [[ibtn("Launch Now", "sch_0", style="success", icon=BTN_EMOJIS["start"])], [ibtn("In 30 Minutes", "sch_30", style="primary", icon=BTN_EMOJIS["start"])], [ibtn("In 1 Hour", "sch_60", style="primary", icon=BTN_EMOJIS["start"])], [ibtn("Cancel", "start_dm", style="danger", icon=BTN_EMOJIS["cross"])]]}
        await safe_edit(query, f"{E_CAL} <i><b>Campaign Timing:</b>\n\nWhen should the message sequence begin dispatching?</i>", btn)

    elif data.startswith("sch_"):
        delay = int(data.split("_")[1])
        u_state = USER_STATES.get(user_id, {})
        if not u_state:
            return await api_send(user_id, f"{E_WRN} <i><b>Session timed out!</b> Please re-launch your campaign.</i>")

        asyncio.create_task(setup_and_execute_dm(
            user_id,
            u_state.get("limit", 0),
            u_state.get("filter", "flt_all"),
            delay,
            u_state.get("is_free_ch", False),
            u_state.get("link"),
            u_state.get("raw_link"),
            u_state.get("sess_idx", "all"),
            client
        ))
        USER_STATES.pop(user_id, None)
        await safe_edit(query, f"{E_CHK} <i><b>Campaign Setup Finished!</b>\nThe automation engine will run in the background. Use <code>/chk</code> to observe real-time progress.</i>")

    elif data == "how_to_use":
        text = f"{E_ADM} <i><b>Documentation & Terms</b>\n\n1. Connect your account sessions via the main menu.\n2. Ensure your account holds Admin permissions in target groups.\n3. Launch campaigns via 'Start Mass DM Campaign'.\n\nAll subscriptions and orders are final. Use responsibly.</i>"
        await safe_edit(query, text, {"inline_keyboard": [[ibtn("Back to Menu", "back_home", style="primary", icon=BTN_EMOJIS["home"])]]})

    elif data == "back_home":
        first_name = html.escape(query.from_user.first_name if query.from_user else "User")
        try: await query.message.delete()
        except Exception: pass
        await send_home(user_id, first_name, config)

async def admin_manual_approve(client, query):
    if query.from_user.id not in ADMINS: return
    parts = query.data.split("_")
    action, target, days = parts[0], parts[1], int(parts[2])
    try: price_paid = float(parts[3]) if len(parts) > 3 else 0.0
    except ValueError: price_paid = 0.0
    cap = query.message.caption or ""
    if "APPROVED BY ADMIN" in cap or "REJECTED BY ADMIN" in cap:
        return await query.answer("This request was already processed.", show_alert=True)

    if action == "manapp":
        u = await get_user(target); current_time = time.time()
        nex = max(current_time, u.get("premium_expiry", 0)) + (days * 86400)
        await users_col.update_one({"_id": target}, {"$set": {"premium_expiry": nex}})
        exp_str = get_ist_ts_str(nex)
        try: await api_send(target, f"{E_DIA} <i><b>Payment Approved by Administrator! ({days} Days)</b>\n\n{E_GIFT} <b>VIP Status Valid Until:</b>\n{E_CAL} <b>{exp_str}</b></i>", effect_id=FIRE_EFFECT_ID)
        except: pass
        if price_paid > 0:
            amt = int(price_paid) if float(price_paid).is_integer() else price_paid
            today_date = get_ist_str("%Y-%m-%d")
            await settings_col.update_one({"_id": "config"}, {"$inc": {"total_sales_inr": amt, f"sales_history.{today_date}": amt}})

        payload = {"chat_id": query.message.chat.id, "message_id": query.message.id, "caption": cap + f"\n\n{E_CHK} <b>APPROVED BY ADMIN</b>", "parse_mode": "HTML"}
        async with aiohttp.ClientSession() as session:
            await session.post(f"https://api.telegram.org/bot{BOT_TOKEN}/editMessageCaption", json=payload)
    else:
        payload = {"chat_id": query.message.chat.id, "message_id": query.message.id, "caption": cap + f"\n\n{E_CROSS} <b>REJECTED BY ADMIN</b>", "parse_mode": "HTML"}
        async with aiohttp.ClientSession() as session:
            await session.post(f"https://api.telegram.org/bot{BOT_TOKEN}/editMessageCaption", json=payload)
        try: await api_send(target, f"{E_WRN} <i><b>Payment rejected by administrator.</b> Contact support if funds were deducted.</i>")
        except: pass

async def handle_states(client, message):
    if not message.text and not message.photo and not get_fwd_chat(message): return
    user_id = str(message.chat.id)
    if message.text and message.text.startswith("/"):
        if user_id in USER_STATES: USER_STATES.pop(user_id, None)
        return

    try:
        if user_id not in USER_STATES: return
        state = USER_STATES[user_id].get("state")
        config = await settings_col.find_one({"_id": "config"})

        if state == "ADM_WAIT_CREATE_PROMO":
            val = message.text.strip() if message.text else ""
            parts = val.split()
            if len(parts) != 2 or not re.fullmatch(r"[A-Za-z0-9_-]{3,32}", parts[0]) or not parts[1].isdigit() or int(parts[1]) < 1:
                return await api_send(user_id, f"{E_WRN} Invalid format. Send <code>EIZEN 100</code> (code name and number of days). Try again or /cancel.")
            code, days = parts[0].upper(), int(parts[1])
            codes = dict(config.get("promo_codes", {}))
            if code in codes:
                return await api_send(user_id, f"{E_WRN} Promo code <code>{html.escape(code)}</code> already exists. Choose another code.")
            codes[code] = {"days": days, "claimed_by": []}
            await settings_col.update_one({"_id": "config"}, {"$set": {"promo_codes": codes}})
            USER_STATES.pop(user_id, None)
            return await api_send(user_id, f"{E_CHK} Promo code <code>{html.escape(code)}</code> created successfully for <b>{days} days</b> of Premium.")

        if state == "WAITING_AUTO_REPLY_TEXT":
            if not message.text or not message.text.strip():
                return await api_send(user_id, "Please send a text message for the auto reply.")
            reply_text = message.text.strip()
            await users_col.update_one({"_id": user_id}, {"$set": {"auto_reply_text": reply_text}})
            USER_STATES.pop(user_id, None)
            return await api_send(user_id, f"{E_CHK} Static Auto Reply saved.", {"inline_keyboard": [[ibtn("Auto Reply Settings", "auto_reply_menu", style="success")], [ibtn("Main Menu", "back_home", style="primary")]]})

        if state == "WAITING_AI_PROMPT":
            if not message.text or not message.text.strip():
                return await api_send(user_id, "Please send a valid AI prompt text.")
            await users_col.update_one({"_id": user_id}, {"$set": {"ai_prompt": message.text.strip(), "auto_reply_mode": "ai"}})
            USER_STATES.pop(user_id, None)
            return await api_send(user_id, f"{E_CHK} <b>AI Sales Closer Prompt Saved!</b>", {"inline_keyboard": [[ibtn("Auto Reply Settings", "auto_reply_menu", style="success")], [ibtn("Main Menu", "back_home", style="primary")]]})

        if state == "WAITING_AI_KEY":
            if not message.text or not message.text.strip():
                return await api_send(user_id, "Please send an API key or type <code>default</code>.")
            val_k = "" if message.text.strip().lower() == "default" else message.text.strip()
            await users_col.update_one({"_id": user_id}, {"$set": {"ai_api_key": val_k}})
            USER_STATES.pop(user_id, None)
            return await api_send(user_id, f"{E_CHK} <b>AI API Key Updated!</b>", {"inline_keyboard": [[ibtn("Auto Reply Settings", "auto_reply_menu", style="success")], [ibtn("Main Menu", "back_home", style="primary")]]})

        if state == "WAITING_CLONE_TOKEN":
            tok = (message.text or "").strip()
            if not re.fullmatch(r"\d{6,15}:[A-Za-z0-9_-]{25,50}", tok):
                return await api_send(user_id, f"{E_WRN} Invalid Bot Token format! Get a valid token from @BotFather or tap Cancel.")
            wait_m = await api_send(user_id, f"{E_SYNC} <i>Verifying & Deploying Your Child Bot...</i>")
            async with aiohttp.ClientSession() as session:
                async with session.get(f"https://api.telegram.org/bot{tok}/getMe") as resp:
                    res = await resp.json()
            if not res.get("ok"):
                return await api_edit(wait_m.chat.id, wait_m.id, f"{E_CROSS} <b>Invalid or Revoked Bot Token!</b> Please check @BotFather and try again.")
            binfo = res["result"]
            bid_str = str(binfo["id"])
            b_uname = binfo.get("username", "Bot")
            b_title = binfo.get("first_name", "DMS PRO BOT")
            cbots = dict(config.get("child_bots", {}))
            cbots[bid_str] = {"token": tok, "owner_id": user_id, "username": b_uname, "title": b_title}
            await settings_col.update_one({"_id": "config"}, {"$set": {"child_bots": cbots}})
            started = await start_child_bot_instance(bid_str, cbots[bid_str])
            USER_STATES.pop(user_id, None)
            if started:
                try: await wait_m.delete()
                except Exception: pass
                return await api_send(
                    user_id,
                    f"{E_CHK} <b>Your Bot Is Live!</b>\n\n🤖 <b>Bot:</b> @{html.escape(b_uname)}\n👑 <b>Owner:</b> <code>{user_id}</code>\n\nOpen your bot and send <code>/start</code>!",
                    {"inline_keyboard": [[ibtn(f"🚀 Open @{b_uname}", url=f"https://t.me/{b_uname}", style="success")], [ibtn("🏠 Main Menu", "back_home", style="primary")]]},
                    effect_id=FIRE_EFFECT_ID
                )
            return await api_edit(wait_m.chat.id, wait_m.id, f"{E_WRN} Bot saved, but could not start right now. Contact admin.")

        if state == "WAITING_TRACK_URL":
            raw_u = (message.text or "").strip()
            if not raw_u.startswith(("http://", "https://", "t.me/")):
                return await api_send(user_id, f"{E_WRN} Please send a valid URL starting with <code>https://</code> or <code>t.me/</code>")
            if raw_u.startswith("t.me/"):
                raw_u = "https://" + raw_u
            code = secrets.token_hex(3).upper()
            tlinks = dict(config.get("tracked_links", {}))
            tlinks[code] = {"owner_id": user_id, "url": raw_u, "title": raw_u.split("//")[-1][:25], "clicks": 0, "unique_users": []}
            await settings_col.update_one({"_id": "config"}, {"$set": {"tracked_links": tlinks}})
            USER_STATES.pop(user_id, None)
            bot_me = await client.get_me()
            short_trk = f"https://t.me/{bot_me.username}?start=trk_{code}"
            return await api_send(
                user_id,
                f"{E_CHK} <b>Tracked Link Created!</b>\n\n🔗 <b>Copy & Paste in Your DM Message:</b>\n<code>{short_trk}</code>\n\n🎯 <b>Destination:</b> {html.escape(raw_u)}",
                {"inline_keyboard": [[ibtn("📊 View Live Clicks", "link_tracker_menu", style="success")], [ibtn("🏠 Main Menu", "back_home", style="primary")]]}
            )

        if state == "WAITING_CUSTOM_MSG":
            if message.text and message.text.strip():
                await users_col.update_one(
                    {"_id": user_id},
                    {"$set": {"custom_msg_type": "text", "custom_msg": message.text, "custom_caption": ""}},
                )
                saved_label = "Text message"
            elif message.photo:
                await users_col.update_one(
                    {"_id": user_id},
                    {"$set": {"custom_msg_type": "photo", "custom_msg": message.photo.file_id, "custom_caption": message.caption or ""}},
                )
                saved_label = "Photo message"
            else:
                return await api_send(user_id, f"{E_WRN} Please send a text message or a photo with an optional caption.")
            USER_STATES.pop(user_id, None)
            return await api_send(
                user_id,
                f"{E_CHK} <b>{saved_label} saved successfully!</b>\nYou can use it in your next campaign.",
                {"inline_keyboard": [[ibtn("Back to Main Menu", "back_home", style="primary", icon=BTN_EMOJIS["home"])]]},
            )

        if state == "WAITING_PROMO_CODE":
            code = (message.text or "").strip().upper()
            codes = dict(config.get("promo_codes", {}))
            promo = codes.get(code)
            if not promo:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_CROSS} Invalid promo code. Please open Redeem Promo Code and try again.")
            u = await get_user(user_id)
            claimed = list(promo.get("claimed_by", []))
            if claimed:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} This promo code has already been claimed and cannot be reused.")
            if code in u.get("claimed_promos", []):
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} You have already claimed this promo code.")
            days = int(promo.get("days", 0))
            if days < 1:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} This promo code is unavailable.")
            claimed.append(user_id)
            promo["claimed_by"] = claimed
            codes[code] = promo
            await settings_col.update_one({"_id": "config"}, {"$set": {"promo_codes": codes}})
            cur = time.time()
            nex = max(cur, u.get("premium_expiry", 0)) + (days * 86400)
            await users_col.update_one({"_id": user_id}, {"$set": {"premium_expiry": nex}, "$addToSet": {"claimed_promos": code}})
            USER_STATES.pop(user_id, None)
            return await api_send(user_id, f"{E_CHK} Promo code redeemed successfully!\n{E_GIFT} <b>{days} days</b> of VIP Premium added.\n{E_CAL} <b>Valid until:</b> {get_ist_ts_str(nex)}", effect_id=FIRE_EFFECT_ID)

        if state == "WAITING_GETID_USER":
            again = "getid_user"
            fu = _get_fwd_user(message)
            if fu is None and not message.text:
                return await api_send(user_id, f"{E_WRN} Send a @username or forward a message from the user.")
            if fu is None and (getattr(message, "forward_from_chat", None) or getattr(message, "forward_origin", None) or getattr(message, "forward_sender_name", None)):
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} This user has hidden their forwarding info (privacy settings). Send their @username instead.", _getid_kb(again))
            try:
                if fu is None:
                    target = _parse_tg_target(message.text)
                    if target is None or isinstance(target, tuple):
                        return await api_send(user_id, f"{E_WRN} Invalid input. Send a valid @username (e.g. <code>@durov</code>) or forward a message.")
                    fu = await bot.get_users(target)
                name = html.escape(" ".join(x for x in [fu.first_name or "", fu.last_name or ""] if x).strip() or "—")
                uname = f"@{fu.username}" if getattr(fu, "username", None) else "No username"
                kind = "🤖 Bot" if getattr(fu, "is_bot", False) else "👤 User"
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_CHK} <b>User Found</b>\n\n<b>Name:</b> {name}\n<b>Username:</b> {html.escape(uname)}\n<b>Type:</b> {kind}\n{E_ID} <b>ID:</b> <code>{fu.id}</code>", _getid_kb(again))
            except Exception:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_CROSS} <b>User not found.</b>", _getid_kb(again))

        if state == "WAITING_GETID_CHAT":
            again = "getid_chat"
            chat = get_fwd_chat(message)
            if chat is None and not message.text:
                return await api_send(user_id, f"{E_WRN} Send a @username / t.me link or forward a message from the channel/group.")
            try:
                if chat is None:
                    target = _parse_tg_target(message.text)
                    if target is None:
                        return await api_send(user_id, f"{E_WRN} Invalid input. Send a @username, a t.me link, or forward a message.")
                    if isinstance(target, tuple):
                        u = await get_user(user_id)
                        if not u.get("sessions"):
                            USER_STATES.pop(user_id, None)
                            return await api_send(user_id, f"{E_WRN} Private invite links need a connected session that is already a member.", _getid_kb(again))
                        ub = Client(f"getid_{user_id}_{int(time.time())}", api_id=API_ID, api_hash=API_HASH, session_string=u["sessions"][0], in_memory=True)
                        try:
                            await ub.start()
                            chat = await ub.get_chat(target[1])
                        finally:
                            try: await ub.stop()
                            except Exception: pass
                    else:
                        chat = await bot.get_chat(target)
                title = html.escape(str(getattr(chat, "title", None) or getattr(chat, "first_name", None) or "—"))
                uname = f"@{chat.username}" if getattr(chat, "username", None) else "Private (no username)"
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_CHK} <b>Chat Found</b>\n\n<b>Title:</b> {title}\n<b>Type:</b> {_chat_type_label(chat)}\n<b>Username:</b> {html.escape(uname)}\n{E_ID} <b>ID:</b> <code>{chat.id}</code>", _getid_kb(again))
            except Exception:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_CROSS} <b>Chat not found.</b>", _getid_kb(again))

        if state == "ADM_WAIT_START_PHOTO" and int(user_id) in ADMINS:
            if message.photo:
                await settings_col.update_one({"_id": "config"}, {"$set": {"start_photo": message.photo.file_id}})
                USER_STATES.pop(user_id, None)
                cfg = await settings_col.find_one({"_id": "config"})
                await api_send(user_id, f"{E_CHK} <i><b>Start photo save ho gayi!</b></i>")
                text, kb = start_photo_menu(cfg)
                return await api_send(user_id, text, kb)
            return await api_send(user_id, f"{E_WRN} <i>Please ek <b>photo</b> bhejo.</i>")

        if state and state.startswith("ADM_WAIT_"):
            val = message.text.strip() if message.text else ""

            if state == "ADM_WAIT_ADD_CHANNEL":
                mode = USER_STATES.get(user_id, {}).get("mode", "public")
                USER_STATES.pop(user_id, None)
                retry_kb = {"inline_keyboard": [[ibtn("Try Again", "adm_add_private" if mode == "private" else "adm_add_public", style="primary", icon=BTN_EMOJIS["add"])]]}
                try:
                    info = await resolve_fsub_channel(message, val, want_request=(mode == "private"))
                except ValueError as ve:
                    return await api_send(user_id, f"{E_CROSS} <i><b>Channel add nahi hua:</b>\n{html.escape(str(ve))}</i>", retry_kb)
                except Exception as err:
                    return await api_send(user_id, f"{E_CROSS} <i><b>Failed to resolve channel:</b> <code>{html.escape(str(err))}</code></i>", retry_kb)

                fsubs = list(config.get("fsub_channels", []))
                if any(str(c.get("id")) == info["id"] for c in fsubs):
                    return await api_send(user_id, f"{E_WRN} <i>This channel is already registered!</i>", {"inline_keyboard": [[ibtn("Back to Channels", "adm_cat_channels", style="primary", icon=BTN_EMOJIS["target"])]]})

                fsubs.append({"id": info["id"], "title": info["title"], "link": info["link"], "public": info["public"], "request": bool(info["request_needed"])})
                await settings_col.update_one({"_id": "config"}, {"$set": {"fsub_channels": fsubs}})
                kind = "🌐 Public" if info["public"] else ("🔒 Private (Join Request)" if info["request_needed"] else "🔒 Private")
                report = "\n".join(describe_channel_checks(info))
                return await api_send(user_id, f"{E_CHK} <i><b>Channel successfully added!</b>\n\n<b>Type:</b> {kind}\n<b>Title:</b> {html.escape(info['title'])}\n<b>ID:</b> <code>{info['id']}</code>\n<b>Link:</b> {html.escape(str(info['link']))}\n\n<b>Verification:</b>\n{report}</i>", {"inline_keyboard": [[ibtn("Verify All Channels", "adm_verify_channels", style="primary")], [ibtn("View Channels", "adm_cat_channels", style="success", icon=BTN_EMOJIS["target"])]]})

            USER_STATES.pop(user_id, None)

            if state == "ADM_WAIT_MANUAL":
                await settings_col.update_one({"_id": "config"}, {"$set": {"upi_manual": val}})
                return await api_send(user_id, f"{E_CHK} <i>UPI ID updated to: <code>{val}</code></i>", {"inline_keyboard": [[ibtn("Back to Payment Settings", "adm_cat_pay", style="primary", icon=BTN_EMOJIS["money"])]]})

            elif state == "ADM_WAIT_RZP":
                if val.lower() == "none":
                    await settings_col.update_one({"_id": "config"}, {"$set": {"razorpay_key": "none"}})
                    return await api_send(user_id, f"{E_CHK} <i>Razorpay Auto-Pay disabled.</i>", {"inline_keyboard": [[ibtn("Back to Payment Settings", "adm_cat_pay", style="primary")]]})
                if ":" not in val:
                    return await api_send(user_id, f"{E_WRN} <i>Format must be <code>rzp_live_KEY:SECRET</code></i>")
                await settings_col.update_one({"_id": "config"}, {"$set": {"razorpay_key": val}})
                return await api_send(user_id, f"{E_CHK} <i><b>Instant Auto-Pay Enabled!</b></i>", {"inline_keyboard": [[ibtn("Back to Payment Settings", "adm_cat_pay", style="success")]]})

            elif state == "ADM_WAIT_AIKEY":
                await settings_col.update_one({"_id": "config"}, {"$set": {"global_ai_key": "none" if val.lower() == "none" else val}})
                return await api_send(user_id, f"{E_CHK} <i>Global AI API Key updated!</i>", {"inline_keyboard": [[ibtn("Back to Dashboard", "adm_home", style="primary")]]})

            elif state in ["ADM_WAIT_MANUALQR"]:
                if message.photo:
                    await settings_col.update_one({"_id": "config"}, {"$set": {"qr_manual": message.photo.file_id}})
                    return await api_send(user_id, f"{E_CHK} <i>QR Code updated successfully!</i>", {"inline_keyboard": [[ibtn("Back to Payment Settings", "adm_cat_pay", style="primary", icon=BTN_EMOJIS["money"])]]})
                elif val.lower() == "none":
                    await settings_col.update_one({"_id": "config"}, {"$set": {"qr_manual": "none"}})
                    return await api_send(user_id, f"{E_CHK} <i>QR Code removed.</i>", {"inline_keyboard": [[ibtn("Back to Payment Settings", "adm_cat_pay", style="primary", icon=BTN_EMOJIS["money"])]]})
                else:
                    return await api_send(user_id, f"{E_WRN} <i>Please provide a photo or type 'none'.</i>")

            elif state in ["ADM_WAIT_P_1D", "ADM_WAIT_P_3D", "ADM_WAIT_P_7D", "ADM_WAIT_P_1M"]:
                plan_map = {"ADM_WAIT_P_1D": "1d", "ADM_WAIT_P_3D": "3d", "ADM_WAIT_P_7D": "7d", "ADM_WAIT_P_1M": "1m"}
                p_code = plan_map[state]
                if not re.fullmatch(r"\d+(\.\d+)?", val.strip()) or float(val) <= 0:
                    return await api_send(user_id, f"{E_WRN} <i>Invalid amount! Send only the price in rupees (e.g. <code>25</code>)</i>")
                amt = val.strip()
                await settings_col.update_one({"_id": "config"}, {"$set": {f"price_{p_code}_inr": amt}})
                return await api_send(user_id, f"{E_CHK} <i>Pricing for {p_code.upper()} updated: ₹{amt}</i>", {"inline_keyboard": [[ibtn("Return to Pricing", "adm_cat_price", style="primary", icon=BTN_EMOJIS["diamond"])]]})

            elif state == "ADM_WAIT_REQALL":
                if val.lower() == "none":
                    await settings_col.update_one({"_id": "config"}, {"$set": {"reqall_id": "none", "reqall_link": "none"}})
                    return await api_send(user_id, f"{E_CHK} <i>Mandatory Request Channel Disabled.</i>", {"inline_keyboard": [[ibtn("Return to Channels", "adm_cat_channels", style="primary", icon=BTN_EMOJIS["target"])]]})
                parts = val.split()
                if len(parts) >= 2:
                    await settings_col.update_one({"_id": "config"}, {"$set": {"reqall_id": parts[0], "reqall_link": parts[1]}})
                    return await api_send(user_id, f"{E_CHK} <i>Mandatory Request Channel set!</i>", {"inline_keyboard": [[ibtn("Return to Channels", "adm_cat_channels", style="primary", icon=BTN_EMOJIS["target"])]]})
                return await api_send(user_id, f"{E_WRN} <i>Format: <code>Chat_ID Invite_Link</code></i>")

            elif state == "ADM_WAIT_FREECH":
                parts = val.split()
                if len(parts) >= 2:
                    await settings_col.update_one({"_id": "config"}, {"$set": {"free_channel_id": parts[0], "free_channel_link": parts[1]}})
                    return await api_send(user_id, f"{E_CHK} <i>Free Target Channel configured!</i>", {"inline_keyboard": [[ibtn("Return to Channels", "adm_cat_channels", style="primary", icon=BTN_EMOJIS["target"])]]})
                return await api_send(user_id, f"{E_WRN} <i>Format: <code>Chat_ID Invite_Link</code></i>")

            elif state in ["ADM_WAIT_LOGCH", "ADM_WAIT_SUCCLOG", "ADM_WAIT_LDBCH"]:
                field_map = {"ADM_WAIT_LOGCH": "log_channel", "ADM_WAIT_SUCCLOG": "success_log_channel", "ADM_WAIT_LDBCH": "leaderboard_channel"}
                f_name = field_map[state]
                await settings_col.update_one({"_id": "config"}, {"$set": {f_name: val}})
                return await api_send(user_id, f"{E_CHK} <i>{f_name} route updated to: <code>{val}</code></i>", {"inline_keyboard": [[ibtn("Return to Channels", "adm_cat_channels", style="primary", icon=BTN_EMOJIS["target"])]]})

            elif state in ["ADM_WAIT_FREETRIAL", "ADM_WAIT_DELAY", "ADM_WAIT_LDBTIME", "ADM_WAIT_REFBONUS"]:
                if not val.isdigit():
                    return await api_send(user_id, f"{E_WRN} <i>Value must be numeric!</i>")
                limit_map = {"ADM_WAIT_FREETRIAL": "free_trial_limit", "ADM_WAIT_DELAY": "msg_delay", "ADM_WAIT_LDBTIME": "ldb_time", "ADM_WAIT_REFBONUS": "ref_bonus"}
                f_name = limit_map[state]
                await settings_col.update_one({"_id": "config"}, {"$set": {f_name: int(val)}})
                return await api_send(user_id, f"{E_CHK} <i>{f_name} updated to: <code>{val}</code></i>", {"inline_keyboard": [[ibtn("Return to Limits", "adm_cat_limits", style="primary", icon=BTN_EMOJIS["setting"])]]})

            elif state == "ADM_WAIT_CHECKUSER":
                u = await get_user(val)
                is_p = "Yes" if u.get('premium_expiry', 0) > time.time() else "No"
                details = f"""{E_PROF} <i><b>User Information:</b>\n\n{E_ID} <b>User ID:</b> <code>{u['_id']}</code>\n{E_DIA} <b>VIP Status:</b> {is_p}\n{E_STAT} <b>Lifetime DMs Sent:</b> {u.get('total_dms', 0)}\n{E_ACT} <b>Connected Sessions:</b> {len(u.get('sessions', []))}\n{E_STOP} <b>Suspended:</b> {'Yes' if u.get('banned') else 'No'}</i>"""
                return await api_send(user_id, details, {"inline_keyboard": [[ibtn("Return to User Directory", "adm_cat_users", style="primary", icon=BTN_EMOJIS["user"])]]})

            elif state == "ADM_WAIT_CLEARSESS":
                await users_col.update_one({"_id": val}, {"$set": {"sessions": []}})
                return await api_send(user_id, f"{E_CHK} <i>Sessions cleared for user: <code>{val}</code></i>", {"inline_keyboard": [[ibtn("Return to User Directory", "adm_cat_users", style="primary", icon=BTN_EMOJIS["user"])]]})

            elif state == "ADM_WAIT_GIVEPREM":
                parts = val.split()
                if len(parts) != 2 or not parts[1].isdigit():
                    return await api_send(user_id, f"{E_WRN} <i>Format: <code>User_ID Days</code> (e.g. <code>12345678 30</code>)</i>")
                t, d = parts[0], int(parts[1])
                u = await get_user(t); cur = time.time()
                nex = (u.get("premium_expiry", 0) + (d * 86400)) if u.get("premium_expiry", 0) > cur else (cur + (d * 86400))
                await users_col.update_one({"_id": t}, {"$set": {"premium_expiry": nex}})
                return await api_send(user_id, f"{E_CHK} <i>VIP Access granted to {t} for {d} days!</i>", {"inline_keyboard": [[ibtn("Return to User Directory", "adm_cat_users", style="primary", icon=BTN_EMOJIS["crown"])]]})

            elif state == "ADM_WAIT_REMPREM":
                await users_col.update_one({"_id": val}, {"$set": {"premium_expiry": 0}})
                return await api_send(user_id, f"{E_CHK} <i>VIP Access revoked for user: <code>{val}</code></i>", {"inline_keyboard": [[ibtn("Return to User Directory", "adm_cat_users", style="primary", icon=BTN_EMOJIS["ban"])]]})

            elif state == "ADM_WAIT_BANUSER":
                await users_col.update_one({"_id": val}, {"$set": {"banned": True}})
                return await api_send(user_id, f"{E_CHK} <i>User {val} has been suspended!</i>", {"inline_keyboard": [[ibtn("Return to User Directory", "adm_cat_users", style="primary", icon=BTN_EMOJIS["ban"])]]})

            elif state == "ADM_WAIT_UNBANUSER":
                await users_col.update_one({"_id": val}, {"$set": {"banned": False}})
                return await api_send(user_id, f"{E_CHK} <i>User {val} has been reactivated!</i>", {"inline_keyboard": [[ibtn("Return to User Directory", "adm_cat_users", style="primary", icon=BTN_EMOJIS["tick"])]]})

        elif state == "ADM_WAITING_BROADCAST":
            USER_STATES.pop(user_id, None)
            c = 0
            status_msg = await api_send(user_id, f"{E_SYNC} <i><b>Broadcasting message to all users...</b></i>")
            async for u in users_col.find({}):
                try:
                    await message.copy(int(u["_id"]))
                    c += 1
                    await asyncio.sleep(0.05)
                except: pass
            return await api_edit(status_msg.chat.id, status_msg.id, f"{E_CHK} <i><b>Broadcast Completed!</b> Delivered to {c} users.</i>", {"inline_keyboard": [[ibtn("Admin Dashboard", "adm_home", style="primary", icon=BTN_EMOJIS["target"])]]})

        elif state == "WAITING_SCRAPE_LINK":
            link = message.text.strip() if message.text else ""
            USER_STATES.pop(user_id, None)
            if not link:
                return await api_send(user_id, f"{E_WRN} <i>Invalid input. Please click 'Scrape Group' and try again.</i>")
            msg = await api_send(user_id, f"{E_SYNC} <i><b>Scanning Group Members & Comment History...</b></i>")
            asyncio.create_task(run_real_scraper(user_id, link, msg))

        elif state == "WAITING_FWD_LINK":
            msg_disp = ""
            if get_fwd_chat(message) and getattr(get_fwd_chat(message), 'username', None):
                ch_username = get_fwd_chat(message).username
                msg_id = get_fwd_msg_id(message)
                await users_col.update_one({"_id": user_id}, {"$set": {"custom_msg_type": "forward_link", "custom_msg": f"{ch_username}|{msg_id}", "custom_caption": ""}})
                msg_disp = f"[Forwarded Post] @{ch_username}/{msg_id}"

            elif message.text and "t.me/" in message.text:
                link = message.text.strip()
                try:
                    parts = link.split("/")
                    msg_id = parts[-1]
                    ch_username = parts[-2]
                    await users_col.update_one({"_id": user_id}, {"$set": {"custom_msg_type": "forward_link", "custom_msg": f"{ch_username}|{msg_id}", "custom_caption": ""}})
                    msg_disp = f"[Forward Link] {ch_username}/{msg_id}"
                except Exception:
                    USER_STATES.pop(user_id, None)
                    return await api_send(user_id, f"{E_WRN} <i>Invalid link format. Extraction aborted.</i>")

            elif message.text:
                await users_col.update_one({"_id": user_id}, {"$set": {"custom_msg_type": "text", "custom_msg": message.text, "custom_caption": ""}})
                msg_disp = html.escape(message.text)

            elif message.photo:
                await users_col.update_one({"_id": user_id}, {"$set": {"custom_msg_type": "photo", "custom_msg": message.photo.file_id, "custom_caption": message.caption or ""}})
                msg_disp = "[Photo Message]"

            else:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} <i>Invalid format. Please send text, photo, link, or forward a post.</i>")

            USER_STATES.pop(user_id, None)
            u_now = await get_user(user_id)
            scraped_cnt = len(u_now.get("scraped_users", []))
            text = f"{E_PLAY} <i><b>Campaign Launch Terminal</b>\n\n{E_GLOBE} <b>Queued Content:</b>\n<code>{msg_disp}</code>\n\nChoose your audience or update your message below:</i>"
            btn = {"inline_keyboard": [
                [ibtn("Target Channel Join Requests", "tgt_own", style="primary", icon=BTN_EMOJIS["target"]), ibtn("Target Dialog DMs", "tgt_alt_dms", style="success", icon=BTN_EMOJIS["user"])],
                [ibtn(f"🧲 DM Scraped Users ({scraped_cnt})", "tgt_scraped", style="success"), ibtn("Target Admin Free Channel", "tgt_free", style="primary", icon=BTN_EMOJIS["target"])],
                [ibtn("Update Content", "set_msg", style="danger", icon=BTN_EMOJIS["setting"]), ibtn("Set Public Post", "set_fwd_msg", style="danger", icon=BTN_EMOJIS["globe"])],
                [ibtn("Back to Main Menu", "back_home", style="primary", icon=BTN_EMOJIS["home"])]
            ]}
            await api_send(user_id, text, kb=btn)

        elif state == "WAITING_MANUAL_UTR":
            utr = message.text.strip() if message.text else ""
            if not utr or len(utr) < 5:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} <i>Invalid reference ID. Process cancelled.</i>")

            USER_STATES[user_id]["utr"] = utr
            USER_STATES[user_id]["state"] = "WAITING_MANUAL_SS"
            await api_send(user_id, f"{E_STAT} <i><b>Step 2/2:</b> Please send the <b>Payment Screenshot</b>:</i>")

        elif state == "WAITING_MANUAL_SS":
            if not message.photo:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} <i>Please attach a valid photo screenshot. Process aborted.</i>")

            user_state_data = USER_STATES.pop(user_id, {})
            days = user_state_data.get("days", 1)
            utr = user_state_data.get("utr", "Unknown")
            price = str(user_state_data.get("price", "0"))

            btn = {"inline_keyboard": [[ibtn("Approve", f"manapp_{user_id}_{days}_{price}", style="success", icon=BTN_EMOJIS["tick"]), ibtn("Reject", f"manrej_{user_id}_{days}_{price}", style="danger", icon=BTN_EMOJIS["cross"])]]}
            for admin in ADMINS:
                try: await api_send(admin, f"{E_MONEY} <i><b>Manual Payment Pending Verification!</b>\n{E_PROF} User ID: <code>{user_id}</code>\nName: {message.from_user.first_name}\n{E_CAL} Duration: {days} Days\n{E_MONEY} Amount: ₹{price}\n{E_CHK} UTR: <code>{utr}</code></i>", kb=btn, photo=message.photo.file_id)
                except: pass
            await api_send(user_id, f"{E_WAIT} <i><b>Submission Received!</b> Sent to admins for review.</i>")

        elif state == "WAITING_PHONE":
            phone = message.text.replace(" ", "") if message.text else ""
            if not phone:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} <i>Invalid phone number. Please try again.</i>")

            if phone.isdigit() and not phone.startswith("+"):
                phone = "+" + phone

            msg = await api_send(user_id, f"{E_SYNC} <i>Connecting to Telegram cloud servers...</i>")
            temp_client = Client(f"session_{user_id}", api_id=API_ID, api_hash=API_HASH, in_memory=True)
            await temp_client.connect()
            try:
                code_info = await temp_client.send_code(phone)
                USER_STATES[user_id].update({"state": "WAITING_OTP", "phone": phone, "phone_code_hash": code_info.phone_code_hash, "temp_client": temp_client})
                await api_edit(msg.chat.id, msg.id, f"{E_STAT} <i><b>OTP Code Dispatched!</b>\n\n{E_CHK} <b>Send with spaces between digits:</b> <code>1 2 3 4 5</code></i>")
            except Exception as e_phone:
                USER_STATES.pop(user_id, None)
                await api_edit(msg.chat.id, msg.id, f"{E_WRN} <i><b>Error:</b> {e_phone}</i>")
                try: await temp_client.disconnect()
                except: pass

        elif state == "WAITING_OTP":
            otp = message.text.replace(" ", "") if message.text else ""
            if not otp:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} <i>Invalid OTP. Please try again.</i>")

            user_state_data = USER_STATES.get(user_id, {})
            temp_client = user_state_data.get("temp_client")
            if not temp_client:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} <i>Session expired. Please start over.</i>")

            msg = await api_send(user_id, f"{E_SYNC} <i>Authenticating OTP code...</i>")
            try:
                await temp_client.sign_in(user_state_data.get("phone"), user_state_data.get("phone_code_hash"), otp)
                ss = await temp_client.export_session_string()
                await users_col.update_one({"_id": user_id}, {"$push": {"sessions": ss}})
                await api_edit(msg.chat.id, msg.id, f"{E_CHK} <i><b>Session Connected Successfully!</b>\nRedirecting to Menu...</i>")
                await temp_client.disconnect(); USER_STATES.pop(user_id, None)
                if (await get_user(user_id)).get("auto_reply_enabled", False):
                    await start_auto_reply_sessions(user_id)

                await asyncio.sleep(1.5); config = await settings_col.find_one({"_id": "config"})
                first_name = html.escape(message.from_user.first_name if message.from_user else "User")
                await send_home(user_id, first_name, config)
            except SessionPasswordNeeded:
                USER_STATES[user_id]["state"] = "WAITING_PASSWORD"
                await api_edit(msg.chat.id, msg.id, f"{E_SHD} <i><b>Two-Step Verification (2FA) Password Required:</b></i>")
            except Exception as e_otp:
                USER_STATES.pop(user_id, None)
                await api_edit(msg.chat.id, msg.id, f"{E_WRN} <i><b>Error:</b> {e_otp}</i>")
                try: await temp_client.disconnect()
                except: pass

        elif state == "WAITING_PASSWORD":
            user_state_data = USER_STATES.get(user_id, {})
            temp_client = user_state_data.get("temp_client")
            if not temp_client:
                USER_STATES.pop(user_id, None)
                return

            msg = await api_send(user_id, f"{E_SYNC} <i>Verifying 2FA password...</i>")
            try:
                await temp_client.check_password(message.text)
                ss = await temp_client.export_session_string()
                await users_col.update_one({"_id": user_id}, {"$push": {"sessions": ss}})
                await api_edit(msg.chat.id, msg.id, f"{E_CHK} <i><b>Session Connected Successfully!</b>\nRedirecting to Menu...</i>")
                await temp_client.disconnect(); USER_STATES.pop(user_id, None)
                if (await get_user(user_id)).get("auto_reply_enabled", False):
                    await start_auto_reply_sessions(user_id)

                await asyncio.sleep(1.5); config = await settings_col.find_one({"_id": "config"})
                first_name = html.escape(message.from_user.first_name if message.from_user else "User")
                await send_home(user_id, first_name, config)
            except Exception as e_pwd:
                USER_STATES.pop(user_id, None)
                await api_edit(msg.chat.id, msg.id, f"{E_WRN} <i><b>Error:</b> {e_pwd}</i>")
                try: await temp_client.disconnect()
                except: pass

        elif state in ("WAITING_LINK", "WAITING_DM_LINK"):
            if not message.text or not message.text.strip():
                return await api_send(user_id, f"{E_WRN} <i>Please send a valid channel link or ID.</i>")
            save_flag = (state == "WAITING_LINK")
            msg = await api_send(user_id, f"{E_SYNC} <i>Analyzing channel parameters...</i>")
            user_data = await get_user(user_id); config = await settings_col.find_one({"_id": "config"})
            asyncio.create_task(check_and_show_stats(client, user_id, user_data, config, message.text.strip(), msg, save_new=save_flag))

        elif state == "WAITING_LIMIT":
            if not message.text or not message.text.isdigit():
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} <i>Please provide a valid numeric value.</i>")

            req_limit = int(message.text)
            if req_limit < 1:
                USER_STATES.pop(user_id, None)
                return await api_send(user_id, f"{E_WRN} <i>Please provide a valid numeric value.</i>")
            if int(user_id) not in ADMINS and not await is_premium(user_id):
                rem_free, _total_free = free_remaining(await get_user(user_id), config)
                if rem_free <= 0:
                    USER_STATES.pop(user_id, None)
                    return await api_send(user_id, f"{E_WRN} <i><b>Trial Limit Reached!</b>\nYour free trial DMs are finished. Please upgrade to VIP.</i>", {"inline_keyboard": [[ibtn("BUY PREMIUM", "buy_premium", style="success", icon=BTN_EMOJIS["diamond"])]]})
                if req_limit > rem_free:
                    await api_send(user_id, f"{E_WRN} <i>Free trial me sirf <b>{rem_free}</b> DM bache hain, isliye limit <b>{rem_free}</b> set ki gayi.</i>")
                    req_limit = rem_free
            USER_STATES[user_id]["limit"] = req_limit; USER_STATES[user_id]["state"] = None
            btn = {"inline_keyboard": [[ibtn("All Audience", "flt_all", style="primary", icon=BTN_EMOJIS["user"])], [ibtn("Recently Online", "flt_recent", style="success", icon=BTN_EMOJIS["tick"])], [ibtn("Active Members", "flt_active", style="primary", icon=BTN_EMOJIS["user"])], [ibtn("VIP Premium Only", "flt_premium", style="danger", icon=BTN_EMOJIS["diamond"])]]}
            await api_send(user_id, f"{E_ADM} <i><b>Target Audience Filtering:</b>\nSelect user audience to engage:</i>", kb=btn)

    except Exception as e_state:
        USER_STATES.pop(user_id, None)
        await api_send(message.chat.id, f"{E_WRN} <i><b>Encountered Error:</b>\n<code>{html.escape(str(e_state))}</code></i>")

# ================= DYNAMIC HANDLER BINDER =================
bot.add_handler(MessageHandler(start_cmd, filters.command("start") & filters.private))
bot.add_handler(MessageHandler(shortcut_cmds, filters.command(["buypremium", "massdm", "myaccount"]) & filters.private))
bot.add_handler(MessageHandler(check_total_public, filters.command(["total", "totaldms"]) & filters.private))
bot.add_handler(MessageHandler(admin_panel, filters.command("admin")))
bot.add_handler(MessageHandler(master_admin_cmds, filters.command(["setwebsitelink", "reqall", "setmanual", "setmanualqr", "setprice1d", "setprice3d", "setprice7d", "setprice1m", "setlogchannel", "setsuccesslog", "setleaderboard", "setfreechannel", "setfreerequest", "setfreetrial", "setfreereq", "setldbtime", "setrefbonus", "setdelay", "ongoing", "sales", "giveprem", "removeprem", "maintenance", "createpromo"])))
bot.add_handler(MessageHandler(shared_admin_cmds, filters.command(["stats", "checkuser", "clearsession", "banuser", "unbanuser", "broadcast"])))
bot.add_handler(MessageHandler(dm_controls, filters.command(["chk", "pause", "resume", "stop"]) & filters.private))
bot.add_handler(MessageHandler(handle_states, filters.private & filters.incoming), group=1)
bot.add_handler(CallbackQueryHandler(cb_handler))
bot.add_handler(CallbackQueryHandler(admin_manual_approve, filters.regex(r"^manapp_") | filters.regex(r"^manrej_")), group=1)
bot.add_handler(MessageHandler(startphoto_cmd, filters.command(["setstartphoto", "removestartphoto"]) & filters.private))
bot.add_handler(ChatJoinRequestHandler(handle_join_requests))

# ================= SYSTEM LAUNCHER =================
async def start_bot():
    if not API_ID or not API_HASH or not BOT_TOKEN:
        print("ERROR: Please set API_ID, API_HASH, and BOT_TOKEN in Environment Variables!")
        return
    print("-----------------------------------")
    await init_db()
    await start_health_server()
    print("-----------------------------------")
    await bot.start()
    print(f"BOT STARTED: {(await bot.get_me()).username}")
    asyncio.create_task(auto_leaderboard_task())
    asyncio.create_task(autosave_task())

    async for saved_user in users_col.find({}):
        if saved_user.get("auto_reply_enabled") and saved_user.get("sessions"):
            await start_auto_reply_sessions(saved_user["_id"])

    cfg = await settings_col.find_one({"_id": "config"})
    for bid, binfo in (cfg.get("child_bots") or {}).items():
        await start_child_bot_instance(bid, binfo)

    await idle()
    print("Shutting down...")
    await flush_all()
    for owner_id in list(AUTO_REPLY_CLIENTS):
        await stop_auto_reply_sessions(owner_id)
    for bid in list(CHILD_BOT_CLIENTS):
        await stop_child_bot_instance(bid)
    await bot.stop()

if __name__ == "__main__":
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(start_bot())
    except KeyboardInterrupt:
        pass
