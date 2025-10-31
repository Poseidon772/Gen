# bot.py — /start + .me + .bin + .gen + Comandos + Dropbox
# Integración completa con bot2.py
# pip install python-telegram-bot==21.4 requests dropbox pytz

import os, json, tempfile, requests, re, random, warnings, time
from pathlib import Path
from datetime import datetime, timezone
import pytz
from typing import Dict, Any, Callable

warnings.filterwarnings("ignore", category=DeprecationWarning)

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, InputFile, Update, User
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
from telegram.error import BadRequest

# ===================== CONFIG =====================
BOT_TOKEN = os.getenv("BOT_TOKEN")
OWNER_ID  = int(os.getenv("OWNER_ID", "0"))

VIDEO_URLS = [
    "https://www.dropbox.com/scl/fi/92skojiff19wrkxvrjrjx/video_1761672856.mp4?rlkey=w39wzzrvxxt2ps4bpptw9gc98&dl=1",
    "https://www.dropbox.com/scl/fi/5txvehlld101it9j9xgpg/video_1761673019.mp4?rlkey=e94mqm4hqqg4ynxpjm5gvhnro&dl=1",
    "https://www.dropbox.com/scl/fi/s9du4rnh889xojq8uycum/video_1761673055.mp4?rlkey=ftl2zxlq2pzh3ix1qzqxa0hmj&dl=1",
    "https://www.dropbox.com/scl/fi/ohizmsrfawxvm0nsgzyhc/video_1761673130.mp4?rlkey=alxyr94nav87zh5fk9jh9kv30&dl=1",
]
IMAGE_URLS = [
    "https://www.dropbox.com/scl/fi/thc9562oou57s5suhtpji/image_1761698946.jpg?rlkey=uvrgt0295qz6pkq48k7i9iwno&dl=1",
    "https://www.dropbox.com/scl/fi/vdvz5mqs74pkr5jbz943d/image_1761698977.jpg?rlkey=hw3e8jmttjhv01y4ounn4pk79&dl=1",
    "https://www.dropbox.com/scl/fi/433tk7cmqtsldg3ixr4su/image_1761699001.jpg?rlkey=awvzxx2mixcngoncwls9nhucz&dl=1",
    "https://www.dropbox.com/scl/fi/na5e58hqwh626bjaei5jh/image_1761699024.jpg?rlkey=ind1rd3eh5w937wchjuemdjjh&dl=1",
]

OWNER_URL   = os.getenv("OWNER_URL", "https://t.me/PoseidonCT")
REFEREN_URL = os.getenv("REFEREN_URL", "https://t.me/+jsx7jCs7dmg4M2Nh")

RL_START = float(os.getenv("RL_START", "2"))
RL_ME    = float(os.getenv("RL_ME", "5"))
RL_BIN   = float(os.getenv("RL_BIN", "3"))
RL_GEN   = float(os.getenv("RL_GEN", "5"))

USE_DROPBOX = True
DROPBOX_APP_KEY = os.getenv("DROPBOX_APP_KEY")
DROPBOX_APP_SECRET = os.getenv("DROPBOX_APP_SECRET")
DROPBOX_REFRESH_TOKEN = os.getenv("DROPBOX_REFRESH_TOKEN")
DROPBOX_STATE_PATH = os.getenv("DROPBOX_STATE_PATH", "/telegram_uploads/state.json")
STATE_FILE = Path("state.json")
TZ = pytz.timezone("America/Lima")

# ===================== BIN/GEN CONFIG =====================
CARD_SCHEMES = {
    "visa":       {"lengths": [16], "prefixes": ["4"], "cvv_len": 3},
    "mastercard": {"lengths": [16], "prefixes": ["51","52","53","54","55"], "cvv_len": 3},
    "amex":       {"lengths": [15], "prefixes": ["34","37"], "cvv_len": 4},
    "diners":     {"lengths": [14], "prefixes": ["300","301","302","303","304","305","36","38"], "cvv_len": 3},
    "discover":   {"lengths": [16], "prefixes": ["6011","65"], "cvv_len": 3},
    "jcb":        {"lengths": [16], "prefixes": ["35"], "cvv_len": 3},
}

COUNTRY_FLAGS = {
    "United States": "🇺🇸", "Canada": "🇨🇦", "Mexico": "🇲🇽", "Argentina": "🇦🇷",
    "Brazil": "🇧🇷", "Chile": "🇨🇱", "Colombia": "🇨🇴", "Peru": "🇵🇪",
    "Venezuela": "🇻🇪", "Spain": "🇪🇸", "France": "🇫🇷", "Germany": "🇩🇪",
    "Italy": "🇮🇹", "United Kingdom": "🇬🇧", "Australia": "🇦🇺", "Japan": "🇯🇵",
    "China": "🇨🇳", "India": "🇮🇳", "Russia": "🇷🇺", "South Korea": "🇰🇷",
    "Netherlands": "🇳🇱", "Belgium": "🇧🇪", "Switzerland": "🇨🇭", "Austria": "🇦🇹",
    "Portugal": "🇵🇹", "Greece": "🇬🇷", "Poland": "🇵🇱", "Czech Republic": "🇨🇿",
    "Hungary": "🇭🇺", "Romania": "🇷🇴", "Ukraine": "🇺🇦", "Ireland": "🇮🇪",
    "New Zealand": "🇳🇿", "Turkey": "🇹🇷", "Saudi Arabia": "🇸🇦", "Egypt": "🇪🇬",
    "Israel": "🇮🇱", "Singapore": "🇸🇬", "Malaysia": "🇲🇾", "Indonesia": "🇮🇩",
    "Philippines": "🇵🇭", "Thailand": "🇹🇭", "Vietnam": "🇻🇳", "Pakistan": "🇵🇰",
    "Bangladesh": "🇧🇩", "South Africa": "🇿🇦", "Nepal": "🇳🇵", "Sri Lanka": "🇱🇰",
    "Unknown": "❓"
}

def welcome_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("- OWNER -", url=OWNER_URL),
         InlineKeyboardButton("- REFEREN -", url=REFEREN_URL)],
        [InlineKeyboardButton("Comandos", callback_data="cmds")]
    ])

def back_kb():
    return InlineKeyboardMarkup([[InlineKeyboardButton("Back ⛔", callback_data="back")]])

COMMANDS_PANEL = (
    "≜ <b>NINJATECH · CMDS</b>\n"
    "— — — — — — — — — — — — — —\n"
    "﹣ <b>Bin Datos</b>\n"
    "◦ <i>Ejemplo</i>: <code>.bin 41472021xxxxxxxx</code>\n"
    "◦ <i>Stado</i>: [ <b>ON ✅</b> ]\n"
    "— — — — — — — — — — — — — —\n"
    "﹣ <b>Generador Cards</b>\n"
    "◦ <i>Ejemplo</i>: <code>.gen cc|mm|yy|cvv</code>\n"
    "◦ <i>State</i>: [ <b>ON ✅</b> ]\n"
    "— — — — — — — — — — — — — —\n"
    "﹣ <b>Informacion</b>\n"
    "◦ <i>Ejemplo</i>: <code>.me</code>\n"
    "◦ <i>State</i>: [ <b>ON ✅</b> ]"
)

# ===================== HELPERS =====================
def retry(fn: Callable, tries=3, base_delay=0.5, *a, **kw):
    for i in range(tries):
        try:
            return fn(*a, **kw)
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(base_delay * (2 ** i))

def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def mention_user(u: User) -> str:
    if u.username: return f"@{u.username}"
    name = (u.full_name or u.first_name or "usuario")
    return f'<a href="tg://user?id={u.id}">{name}</a>'

def build_welcome_caption(user_mention: str, total_users: int) -> str:
    now = datetime.now(TZ).strftime("%H:%M")
    return (
        "+ <b>Bienvenido a NINJATECH</b>\n\n"
        f"• {user_mention}, ¡Para ver mis comandos, interactúa con mis botones!\n\n"
        f"<i>UsersDB:</i> <b>{total_users}</b> | <i>Time</i> > {now} | <i>Peru, Lima</i> 🇵🇪\n\n"
        "→ CCGEN NINJATECH"
    )

# ===================== BIN/GEN UTILS =====================
async def fetch_bin_info(bin_real: str):
    try:
        response = requests.get(f"https://data.handyapi.com/bin/{bin_real}", timeout=5)
        response.raise_for_status()
        api = response.json()
        if api.get("Status") == "SUCCESS":
            return {
                "country": api["Country"]["Name"],
                "scheme": api["Scheme"],
                "type": api["Type"],
                "tier": api["CardTier"],
                "issuer": api["Issuer"],
                "flag": COUNTRY_FLAGS.get(api["Country"]["Name"], "🌍")
            }
    except Exception as e:
        print(f"[ERROR] BIN API falló para {bin_real}: {e}")
    return None

def detect_brand(bin_prefix: str):
    for brand, data in CARD_SCHEMES.items():
        if any(bin_prefix.startswith(pref) for pref in data["prefixes"]):
            return brand, data["lengths"][0], data["cvv_len"]
    return None, None, None

def luhn_checksum(number: int) -> int:
    digits = [int(d) for d in str(number)]
    total = 0
    for i, d in enumerate(reversed(digits)):
        if i % 2 == 1:
            d = d * 2
            if d > 9:
                d -= 9
        total += d
    return total % 10

def calculate_luhn(partial: int) -> int:
    return (10 - luhn_checksum(partial * 10)) % 10

def _parse_exp(month_str: str, year_str: str):
    if not month_str.isdigit() or not (1 <= int(month_str) <= 12):
        return None
    month = f"{int(month_str):02d}"
    if not year_str.isdigit():
        return None
    if len(year_str) == 2:
        year4 = "20" + year_str
    elif len(year_str) == 4:
        year4 = year_str
    else:
        return None
    if int(year4) < datetime.now().year:
        return None
    return (month, year4)

# ===================== STORAGE =====================
class Storage:
    def __init__(self):
        self.state: Dict[str, Any] = {
            "schema_version": 2,
            "users": {},
            "file_ids_video": {},
            "file_ids_photo": {},
            "unique_count": 0
        }
        self.loaded = False

    def _dbx(self):
        import dropbox
        return dropbox.Dropbox(
            oauth2_refresh_token=DROPBOX_REFRESH_TOKEN,
            app_key=DROPBOX_APP_KEY,
            app_secret=DROPBOX_APP_SECRET
        )

    def _load_dropbox(self) -> bool:
        import dropbox
        dbx = self._dbx()
        try:
            _, res = retry(dbx.files_download, 3, 0.6, DROPBOX_STATE_PATH)
            self.state = json.loads(res.content.decode("utf-8"))
            return True
        except dropbox.exceptions.ApiError:
            return False

    def _save_dropbox(self):
        import dropbox
        dbx = self._dbx()
        data = json.dumps(self.state, ensure_ascii=False, indent=2).encode("utf-8")
        retry(
            dbx.files_upload, 3, 0.6, data, DROPBOX_STATE_PATH,
            mode=__import__("dropbox").files.WriteMode("overwrite")
        )

    def _migrate_local_to_dropbox_if_exists(self):
        if STATE_FILE.exists():
            try:
                data = STATE_FILE.read_text(encoding="utf-8")
                json.loads(data)
                dbx = self._dbx()
                retry(
                    dbx.files_upload, 3, 0.6, data.encode("utf-8"), DROPBOX_STATE_PATH,
                    mode=__import__("dropbox").files.WriteMode("overwrite")
                )
                STATE_FILE.unlink(missing_ok=True)
                print("[INFO] state.json migrado a Dropbox y eliminado local.")
            except Exception as e:
                print("[WARN] No se pudo migrar state.json local:", e)

    def _normalize(self):
        s = self.state or {}
        s.setdefault("schema_version", 2)
        s.setdefault("users", {})
        s.setdefault("unique_count", len(s["users"]))
        if "file_ids" in s and "file_ids_video" not in s:
            s["file_ids_video"] = s.pop("file_ids")
        s.setdefault("file_ids_video", {})
        s.setdefault("file_ids_photo", {})

        for uid, u in s["users"].items():
            u.setdefault("idx", 0)
            u.setdefault("username", "")
            u.setdefault("uses", 0)
            u.setdefault("registered_at", now_utc_iso())
            u.setdefault("first_seen_tz", datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S"))
            u.setdefault("start_count", 0)
            u.setdefault("me_count", 0)
            u.setdefault("bin_count", 0)
            u.setdefault("gen_count", 0)
            u.setdefault("last_start_at", "")
            u.setdefault("last_me_at", "")
            u.setdefault("last_bin_at", "")
            u.setdefault("last_gen_at", "")

        self.state = s
        try: self._save_dropbox()
        except Exception: pass

    def load(self):
        if self.loaded: return
        if USE_DROPBOX:
            self._migrate_local_to_dropbox_if_exists()
            if not self._load_dropbox():
                self._save_dropbox()
        self._normalize()
        self.loaded = True

    def save(self):
        if USE_DROPBOX:
            try: self._save_dropbox()
            except Exception as e: print("[WARN] No se pudo guardar en Dropbox:", e)

DB = Storage()

# ===================== RATE LIMIT =====================
def too_fast(user_id: int, kind: str, cooldown: float) -> bool:
    u = DB.state["users"].get(str(user_id), {})
    now = time.time()
    key = "last_" + kind + "_ts"
    last = u.get(key, 0.0)
    if now - float(last) < cooldown:
        return True
    u[key] = now
    return False

# ===================== MEDIA HELPERS =====================
def _download_to_tmp(url: str, suffix: str) -> str:
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp_path = tmp.name
    try:
        with retry(requests.get, 3, 0.6, url, stream=True, timeout=30) as r:
            r.raise_for_status()
            with open(tmp_path, "wb") as f:
                for chunk in r.iter_content(1024 * 512):
                    if chunk: f.write(chunk)
        return tmp_path
    except:
        try: os.remove(tmp_path)
        except: pass
        raise

async def send_video_cached(chat_id: int, context: ContextTypes.DEFAULT_TYPE, url: str, caption: str):
    cache = DB.state["file_ids_video"]
    fid = cache.get(url)
    if fid:
        await context.bot.send_video(chat_id=chat_id, video=fid, caption=caption,
                                     parse_mode=ParseMode.HTML, reply_markup=welcome_kb(),
                                     supports_streaming=True)
        return
    try:
        msg = await context.bot.send_video(chat_id=chat_id, video=url, caption=caption,
                                           parse_mode=ParseMode.HTML, reply_markup=welcome_kb(),
                                           supports_streaming=True)
        cache[url] = msg.video.file_id; DB.save()
    except BadRequest:
        tmp = _download_to_tmp(url, ".mp4")
        try:
            with open(tmp, "rb") as f:
                msg = await context.bot.send_video(chat_id=chat_id, video=InputFile(f), caption=caption,
                                                   parse_mode=ParseMode.HTML, reply_markup=welcome_kb(),
                                                   supports_streaming=True)
            cache[url] = msg.video.file_id; DB.save()
        finally:
            try: os.remove(tmp)
            except: pass

async def send_photo_cached(chat_id: int, context: ContextTypes.DEFAULT_TYPE, url: str, caption: str):
    cache = DB.state["file_ids_photo"]
    fid = cache.get(url)
    if fid:
        await context.bot.send_photo(chat_id=chat_id, photo=fid, caption=caption, parse_mode=ParseMode.HTML)
        return
    try:
        msg = await context.bot.send_photo(chat_id=chat_id, photo=url, caption=caption, parse_mode=ParseMode.HTML)
        cache[url] = msg.photo[-1].file_id; DB.save()
    except BadRequest:
        tmp = _download_to_tmp(url, ".jpg")
        try:
            with open(tmp, "rb") as f:
                msg = await context.bot.send_photo(chat_id=chat_id, photo=InputFile(f), caption=caption,
                                                   parse_mode=ParseMode.HTML)
            cache[url] = msg.photo[-1].file_id; DB.save()
        finally:
            try: os.remove(tmp)
            except: pass

# ===================== CAPTIONS =====================
def me_caption(user: User) -> str:
    u = DB.state["users"].get(str(user.id), {})
    uses = u.get("uses", 0)
    first_seen = u.get("first_seen_tz", "—")
    username = f"@{user.username}" if user.username else "—"
    return (
        f"[#NinjaTechBot] <b>Perfil de {user.first_name}</b>\n"
        "•···························•····························•\n"
        "➤ <b>INFORMACIÓN DE USUARIO</b>\n\n"
        f"[🙎‍♂️] <b>ID</b> ➤ <a href=\"tg://user?id={user.id}\">{user.id}</a>\n"
        f"[🗒] <b>NOMBRE</b> ➤ {user.first_name}\n"
        f"[⚡] <b>USERNAME</b> ➤ {username}\n\n"
        f"[〽️] <b>ROL</b> ➤ Cliente\n"
        f"[📈] <b>RANGO</b> ➤ Usuario\n\n"
        f"[🔎] <b>CONSULTAS</b> ➤ {uses}\n"
        f"[👾] <b>ESTADO</b> ➤ ACTIVO\n"
        f"[📅] <b>DESDE</b> ➤ {first_seen}\n"
        "•···························•····························•"
    )

# ===================== USER STATE OPS =====================
def ensure_user(user_id: int, username: str):
    users = DB.state["users"]
    if str(user_id) not in users:
        users[str(user_id)] = {
            "idx": 0,
            "username": username,
            "registered_at": now_utc_iso(),
            "first_seen_tz": datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S"),
            "uses": 0,
            "start_count": 0,
            "me_count": 0,
            "bin_count": 0,
            "gen_count": 0,
            "last_start_at": "",
            "last_me_at": "",
            "last_bin_at": "",
            "last_gen_at": ""
        }
        DB.state["unique_count"] = len(users)
        DB.save()

def inc_uses(user_id: int, amount: int = 1):
    u = DB.state["users"].get(str(user_id))
    if not u: return
    u["uses"] = int(u.get("uses", 0)) + amount
    DB.save()

# ===================== HANDLERS =====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    DB.load()
    user = update.effective_user
    chat_id = update.effective_chat.id
    ensure_user(user.id, user.username or "")

    if too_fast(user.id, "start", RL_START):
        await context.bot.send_message(chat_id, "⏳ Espera un momento y vuelve a intentar.")
        return

    u = DB.state["users"][str(user.id)]
    u["start_count"] = int(u.get("start_count", 0)) + 1
    u["last_start_at"] = now_utc_iso()
    inc_uses(user.id, 1)

    idx = u.get("idx", 0)
    u["idx"] = (idx + 1) % len(VIDEO_URLS)
    DB.save()

    url = VIDEO_URLS[idx]
    cap = build_welcome_caption(mention_user(user), DB.state["unique_count"])
    await send_video_cached(chat_id, context, url, cap)

async def me_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    DB.load()
    user = update.effective_user
    chat_id = update.effective_chat.id
    ensure_user(user.id, user.username or "")

    if too_fast(user.id, "me", RL_ME):
        await context.bot.send_message(chat_id, "⏳ Dale unos segundos antes de usar .me otra vez.")
        return

    u = DB.state["users"][str(user.id)]
    u["me_count"] = int(u.get("me_count", 0)) + 1
    u["last_me_at"] = now_utc_iso()
    inc_uses(user.id, 1)

    url = random.choice(IMAGE_URLS)
    cap = me_caption(user)
    await send_photo_cached(chat_id, context, url, cap)

# -------- .bin handler --------
async def bin_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    DB.load()
    user = update.effective_user
    chat_id = update.effective_chat.id
    ensure_user(user.id, user.username or "")

    if too_fast(user.id, "bin", RL_BIN):
        await context.bot.send_message(chat_id, "⏳ Espera antes de consultar otro BIN.")
        return

    text = update.message.text.strip()
    bin_input = text[5:].strip()  # después de ".bin "

    if not bin_input.isdigit() or len(bin_input) < 6:
        await context.bot.send_message(chat_id, "Debes colocar un BIN numérico de al menos 6 dígitos.")
        return

    bin_real = bin_input[:6]
    info = await fetch_bin_info(bin_real)

    u = DB.state["users"][str(user.id)]
    u["bin_count"] = int(u.get("bin_count", 0)) + 1
    u["last_bin_at"] = now_utc_iso()
    inc_uses(user.id, 1)

    username = f"@{user.username}" if user.username else user.first_name or "Usuario"

    if info:
        response_text = (
            "🔹 *BIN INFO | [NINJATECH]*\n"
            "─────────────────────────────\n"
            f"• Bin: `{bin_real}`\n"
            f"• Bank: `{info['issuer']}`\n"
            f"• Country: `{info['country']}` {info['flag']}\n"
            f"• Info: `{info['tier']} {info['type']} {info['scheme']}`\n"
            "─────────────────────────────\n"
            f"✅ *Esta Información fue solicitada por* {username}"
        )
    else:
        response_text = "❌ No se pudo obtener información para ese BIN."

    await context.bot.send_message(chat_id, response_text, parse_mode=ParseMode.MARKDOWN)

# -------- .gen handler --------
async def gen_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    DB.load()
    user = update.effective_user
    chat_id = update.effective_chat.id
    ensure_user(user.id, user.username or "")

    if too_fast(user.id, "gen", RL_GEN):
        await context.bot.send_message(chat_id, "⏳ Espera antes de generar más tarjetas.")
        return

    text = update.message.text.strip()
    payload = text[5:].strip()  # después de ".gen "

    parts = payload.split("|")
    bin_input = parts[0].strip()
    bin_clean = re.sub(r"[xX]", "", bin_input).strip()

    if not bin_clean.isdigit():
        await context.bot.send_message(chat_id, "❌ El BIN debe contener solo dígitos (puedes usar 'x' como comodín).")
        return

    brand, length, cvv_len = detect_brand(bin_clean)
    if not brand:
        await context.bot.send_message(chat_id, "❌ BIN desconocido. Prueba con un BIN válido.")
        return

    if len(parts) == 1:
        exp_tuple = None
        cvv_final = None
    elif len(parts) == 3:
        exp_tuple = _parse_exp(parts[1].strip(), parts[2].strip())
        if exp_tuple is None:
            await context.bot.send_message(chat_id, "❌ Formato de expiración inválido. Usa MM|YYYY.")
            return
        cvv_final = None
    elif len(parts) == 4:
        exp_tuple = _parse_exp(parts[1].strip(), parts[2].strip())
        if exp_tuple is None:
            await context.bot.send_message(chat_id, "❌ Formato de expiración inválido. Usa MM|YYYY.")
            return
        cvv_input = parts[3].strip()
        if not cvv_input.isdigit() or len(cvv_input) != cvv_len:
            await context.bot.send_message(chat_id, f"❌ El CVV debe tener {cvv_len} dígitos.")
            return
        cvv_final = cvv_input
    else:
        await context.bot.send_message(
            chat_id,
            "❌ Formato inválido.\n✅ Usa:\n<code>.gen BIN</code>\n<code>.gen BIN|MM|YYYY</code>\n<code>.gen BIN|MM|YYYY|CVV</code>",
            parse_mode=ParseMode.HTML
        )
        return

    bin_real = bin_clean[:6]
    bin_info = await fetch_bin_info(bin_real)

    cards = []
    for _ in range(10):
        current_len = len(bin_clean)
        needed = length - current_len - 1
        if needed < 0:
            bin_partial = bin_clean[:length - 1]
        elif needed > 0:
            bin_partial = bin_clean + ''.join(str(random.randint(0, 9)) for _ in range(needed))
        else:
            bin_partial = bin_clean

        partial_num = int(bin_partial)
        full_number = bin_partial + str(calculate_luhn(partial_num))

        if exp_tuple is None:
            month = f"{random.randint(1,12):02d}"
            year4 = str(random.randint(datetime.now().year + 1, datetime.now().year + 5))
        else:
            month, year4 = exp_tuple

        if cvv_final:
            cvv = cvv_final
        else:
            cvv = ''.join(str(random.randint(0, 9)) for _ in range(cvv_len))

        cards.append(f"{full_number}|{month}|{year4}|{cvv}")

    u = DB.state["users"][str(user.id)]
    u["gen_count"] = int(u.get("gen_count", 0)) + 1
    u["last_gen_at"] = now_utc_iso()
    inc_uses(user.id, 1)

    username = f"@{user.username}" if user.username else f"ID {user.id}"

    if bin_info:
        info_line = f"({bin_info['scheme'].upper()} {bin_info['type']} {bin_info['tier']} {bin_info['country']} {bin_info['issuer']} {bin_info['flag']})"
    else:
        info_line = f"({brand.upper()} UNKNOWN UNKNOWN Unknown Country Unknown Bank 🌍)"

    card_lines = "\n".join(f"`{card}`" for card in cards)
    separator = "━━━━━━━━━━━━━━━━━━━"

    output = (
        f"🔹 Generador Tarjetas | [NINJATECH]\n"
        f"{separator}\n\n"
        f"{card_lines}\n\n"
        f"{separator}\n"
        f"• Bin → {bin_input}\n"
        f"• Format: {bin_input}\n"
        f"• Informacion → {info_line}\n"
        f"{separator}\n"
        f"✅ Esta Información fue solicitada por {username}"
    )

    await context.bot.send_message(chat_id, output, parse_mode=ParseMode.MARKDOWN)

async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if not q: return
    if q.data == "cmds":
        await q.answer()
        await q.message.edit_caption(caption=COMMANDS_PANEL, parse_mode=ParseMode.HTML, reply_markup=back_kb())
    elif q.data == "back":
        await q.answer()
        user = q.from_user
        cap = build_welcome_caption(mention_user(user), DB.state["unique_count"])
        await q.message.edit_caption(caption=cap, parse_mode=ParseMode.HTML, reply_markup=welcome_kb())

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != OWNER_ID:
        return
    DB.load()
    users = DB.state["users"]
    total = len(users)
    uses_total = sum(int(u.get("uses", 0)) for u in users.values())
    cache_v = len(DB.state["file_ids_video"])
    cache_p = len(DB.state["file_ids_photo"])

    top = sorted(users.items(), key=lambda kv: int(kv[1].get("uses", 0)), reverse=True)[:5]
    lines = [f"👥 Users: <b>{total}</b>",
             f"⚙️ Usos totales: <b>{uses_total}</b>",
             f"🎞️ Cache videos: <b>{cache_v}</b> | 🖼 Fotos: <b>{cache_p}</b>"]
    if top:
        lines.append("\n🥇 Top 5 usos:")
        for uid, u in top:
            uname = u.get("username") or "—"
            lines.append(f"• {uid} (@{uname}) → {u.get('uses',0)}")

    await update.effective_chat.send_message("\n".join(lines), parse_mode=ParseMode.HTML)

async def warmup(app: Application):
    if OWNER_ID <= 0:
        return
    bot = app.bot
    DB.load()
    for url in VIDEO_URLS:
        if url in DB.state["file_ids_video"]:
            continue
        try:
            msg = await bot.send_video(OWNER_ID, url, disable_notification=True, supports_streaming=True)
            DB.state["file_ids_video"][url] = msg.video.file_id; DB.save()
        except Exception:
            pass
    for url in IMAGE_URLS:
        if url in DB.state["file_ids_photo"]:
            continue
        try:
            msg = await bot.send_photo(OWNER_ID, url, disable_notification=True)
            DB.state["file_ids_photo"][url] = msg.photo[-1].file_id; DB.save()
        except Exception:
            pass

# ===================== MAIN =====================
def main():
    if not BOT_TOKEN:
        raise RuntimeError("Falta BOT_TOKEN en variables de entorno.")
    if USE_DROPBOX and (not DROPBOX_APP_KEY or not DROPBOX_APP_SECRET or not DROPBOX_REFRESH_TOKEN):
        raise RuntimeError("Faltan credenciales de Dropbox en variables de entorno.")

    app = Application.builder().token(BOT_TOKEN).post_init(warmup).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(MessageHandler(filters.Regex(re.compile(r"^\s*\.me\b", re.I)), me_handler))
    app.add_handler(MessageHandler(filters.Regex(re.compile(r"^\s*\.bin\s+\d{6,}", re.I)), bin_handler))
    app.add_handler(MessageHandler(filters.Regex(re.compile(r"^\s*\.gen\s+", re.I)), gen_handler))

    app.run_polling(allowed_updates=["message", "callback_query"])

if __name__ == "__main__":
    main()