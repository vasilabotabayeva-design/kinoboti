import os
import json
from datetime import datetime
from telegram import (
    Update, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove,
    InlineKeyboardMarkup, InlineKeyboardButton, ChatMember
)
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    CallbackQueryHandler, ConversationHandler, filters, ContextTypes
)

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
SUPER_ADMIN_ID = int(os.environ["ADMIN_TELEGRAM_ID"])

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)

KINOLAR_PATH  = os.path.join(DATA_DIR, "kinolar.json")
ADMINS_PATH   = os.path.join(DATA_DIR, "admins.json")
CONFIG_PATH   = os.path.join(DATA_DIR, "config.json")
FILE_IDS_PATH = os.path.join(DATA_DIR, "file_ids.json")
USERS_PATH    = os.path.join(DATA_DIR, "users.json")

# ---------- yordamchi funksiyalar ----------

def yuklash(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default

def saqlash(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ---------- boshlang'ich ma'lumotlar ----------

DEFAULT_KINOLAR = {
    "1":   "🎬 The Shawshank Redemption (1994)\nRejissyor: Frank Darabont\nJanr: Drama\n⭐ IMDb: 9.3",
    "2":   "🎬 The Godfather (1972)\nRejissyor: Francis Ford Coppola\nJanr: Drama, Kriminal\n⭐ IMDb: 9.2",
    "3":   "🎬 Interstellar (2014)\nRejissyor: Christopher Nolan\nJanr: Fantastika, Drama\n⭐ IMDb: 8.7",
    "4":   "🎬 Inception (2010)\nRejissyor: Christopher Nolan\nJanr: Boeviq, Fantastika\n⭐ IMDb: 8.8",
    "5":   "🎬 The Dark Knight (2008)\nRejissyor: Christopher Nolan\nJanr: Boeviq, Drama\n⭐ IMDb: 9.0",
    "6":   "🎬 Titanic (1997)\nRejissyor: James Cameron\nJanr: Romantik, Drama\n⭐ IMDb: 7.9",
    "7":   "🎬 Avatar (2009)\nRejissyor: James Cameron\nJanr: Fantastika, Sarguzasht\n⭐ IMDb: 7.9",
    "8":   "🎬 The Lion King (1994)\nRejissyor: Roger Allers\nJanr: Multfilm, Drama\n⭐ IMDb: 8.5",
    "9":   "🎬 Gladiator (2000)\nRejissyor: Ridley Scott\nJanr: Tarixiy, Boeviq\n⭐ IMDb: 8.5",
    "10":  "🎬 The Matrix (1999)\nRejissyor: Wachowski opa-singillar\nJanr: Fantastika, Boeviq\n⭐ IMDb: 8.7",
    "11":  "🎬 Schindler's List (1993)\nRejissyor: Steven Spielberg\nJanr: Tarixiy, Drama\n⭐ IMDb: 9.0",
    "12":  "🎬 Pulp Fiction (1994)\nRejissyor: Quentin Tarantino\nJanr: Kriminal, Drama\n⭐ IMDb: 8.9",
    "13":  "🎬 Parasite (2019)\nRejissyor: Bong Joon-ho\nJanr: Drama, Triller\n⭐ IMDb: 8.5",
    "14":  "🎬 Avengers: Endgame (2019)\nRejissyor: Russo Brothers\nJanr: Boeviq, Fantastika\n⭐ IMDb: 8.4",
    "15":  "🎬 Spider-Man: No Way Home (2021)\nRejissyor: Jon Watts\nJanr: Boeviq, Fantastika\n⭐ IMDb: 8.2",
    "16":  "🎬 The Wolf of Wall Street (2013)\nRejissyor: Martin Scorsese\nJanr: Drama, Komediya\n⭐ IMDb: 8.2",
    "17":  "🎬 Joker (2019)\nRejissyor: Todd Phillips\nJanr: Drama, Triller\n⭐ IMDb: 8.4",
    "18":  "🎬 1+1 / Intouchables (2011)\nRejissyor: Olivier Nakache\nJanr: Drama, Komediya\n⭐ IMDb: 8.5",
    "19":  "🎬 Leon: The Professional (1994)\nRejissyor: Luc Besson\nJanr: Boeviq, Drama\n⭐ IMDb: 8.5",
    "20":  "🎬 The Green Mile (1999)\nRejissyor: Frank Darabont\nJanr: Drama, Fantastika\n⭐ IMDb: 8.6",
    "145": "🎬 Forrest Gump (1994)\nRejissyor: Robert Zemeckis\nJanr: Drama, Romantik\n⭐ IMDb: 8.8",
}

KINOLAR  = yuklash(KINOLAR_PATH,  DEFAULT_KINOLAR)
ADMINS   = yuklash(ADMINS_PATH,   [SUPER_ADMIN_ID])
CONFIG   = yuklash(CONFIG_PATH,   {"majburiy_kanal": None})
FILE_IDS = yuklash(FILE_IDS_PATH, {})
USERS    = yuklash(USERS_PATH,    {})

if SUPER_ADMIN_ID not in ADMINS:
    ADMINS.append(SUPER_ADMIN_ID)
    saqlash(ADMINS_PATH, ADMINS)

# ---------- conversation holatlari ----------

(
    ADMIN_MENU,
    ADD_MOVIE_NUM, ADD_MOVIE_TEXT,
    DEL_MOVIE_NUM,
    ADD_ADMIN_ID,
    DEL_ADMIN_ID,
    SET_CHANNEL,
) = range(7)

# ---------- yordamchi tekshiruvlar ----------

def is_admin(user_id: int) -> bool:
    return user_id in ADMINS

async def obuna_tekshir(bot, user_id: int) -> bool:
    kanal = CONFIG.get("majburiy_kanal")
    if not kanal:
        return True
    try:
        member = await bot.get_chat_member(chat_id=kanal, user_id=user_id)
        return member.status not in [ChatMember.LEFT, ChatMember.BANNED]
    except Exception:
        return True

def foydalanuvchini_saqlash(user):
    uid = str(user.id)
    ism = user.first_name or ""
    username = f"@{user.username}" if user.username else "yo'q"
    hozir = datetime.now().strftime("%Y-%m-%d %H:%M")
    if uid not in USERS:
        USERS[uid] = {
            "ism": ism, "username": username,
            "birinchi_kirish": hozir, "oxirgi_faollik": hozir, "xabarlar": 1,
        }
    else:
        USERS[uid]["oxirgi_faollik"] = hozir
        USERS[uid]["xabarlar"] += 1
    saqlash(USERS_PATH, USERS)

# ---------- klaviaturalar ----------

ADMIN_TUGMALAR = [
    "📹 Video yuklash", "🎬 Kino qo'shish",
    "🗑 Kino o'chirish", "📋 Kinolar ro'yxati",
    "📢 Majburiy obuna", "❌ Obunani o'chirish",
    "➕ Admin qo'shish", "➖ Admin o'chirish",
    "👥 Foydalanuvchilar", "📊 Statistika",
]

def admin_reply_klaviatura():
    return ReplyKeyboardMarkup([
        [KeyboardButton("📹 Video yuklash"),    KeyboardButton("🎬 Kino qo'shish")],
        [KeyboardButton("🗑 Kino o'chirish"),   KeyboardButton("📋 Kinolar ro'yxati")],
        [KeyboardButton("📢 Majburiy obuna"),   KeyboardButton("❌ Obunani o'chirish")],
        [KeyboardButton("➕ Admin qo'shish"),   KeyboardButton("➖ Admin o'chirish")],
        [KeyboardButton("👥 Foydalanuvchilar"), KeyboardButton("📊 Statistika")],
    ], resize_keyboard=True)

def admin_menyu_inline():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎬 Kino qo'shish",    callback_data="add_movie"),
         InlineKeyboardButton("🗑 Kino o'chirish",   callback_data="del_movie")],
        [InlineKeyboardButton("📋 Kinolar ro'yxati", callback_data="list_movies")],
        [InlineKeyboardButton("📢 Majburiy obuna",   callback_data="set_channel"),
         InlineKeyboardButton("❌ Obunani o'chirish", callback_data="clear_channel")],
        [InlineKeyboardButton("➕ Admin qo'shish",   callback_data="add_admin"),
         InlineKeyboardButton("➖ Admin o'chirish",  callback_data="del_admin")],
        [InlineKeyboardButton("👥 Adminlar ro'yxati",callback_data="list_admins")],
        [InlineKeyboardButton("📊 Statistika",       callback_data="stats")],
    ])

def bekor_inline():
    return InlineKeyboardMarkup([[InlineKeyboardButton("❌ Bekor qilish", callback_data="cancel")]])

# ---------- post_init ----------

async def post_init(application):
    await application.bot.set_my_description(
        "Bu botda siz:\n"
        "• Mashhur kinolarni tomosha qilishingiz\n"
        "• Kino haqida ma'lumot olishingiz\n"
        "• Janr va reyting bo'yicha kino tanlashingiz mumkin\n\n"
        "Botni ishlatish uchun /start bosing! 🎥"
    )
    await application.bot.set_my_short_description(
        "🎬 Kinolarni toping, tomosha qiling! /start bosing."
    )

# ---------- umumiy handlerlar ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    foydalanuvchini_saqlash(update.effective_user)
    user_id = update.effective_user.id
    ism = update.effective_user.first_name or "do'stim"

    obunali = await obuna_tekshir(update.get_bot(), user_id)
    if not obunali:
        kanal = CONFIG["majburiy_kanal"]
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("📢 Kanalga obuna bo'lish", url=f"https://t.me/{kanal.lstrip('@')}"),
            InlineKeyboardButton("✅ Tekshirish", callback_data="check_sub"),
        ]])
        await update.message.reply_text(
            f"⚠️ Botdan foydalanish uchun kanalimizga obuna bo'ling:\n{kanal}\n\n"
            "Obuna bo'lgach ✅ Tekshirish tugmasini bosing.",
            reply_markup=kb
        )
        return

    if is_admin(user_id):
        await update.message.reply_text(
            f"Assalomu alaykum, {ism}! 👋\n\n"
            f"👨‍💼 *Admin panelga xush kelibsiz!*\n\nQuyidagi tugmalardan foydalaning:",
            parse_mode="Markdown",
            reply_markup=admin_reply_klaviatura()
        )
    else:
        await update.message.reply_text(
            f"Assalomu alaykum, {ism}! 👋\n\n"
            f"🎬 *KINO BOT* ga xush kelibsiz!\n\n"
            f"Kino raqamini yozing. Mavjud kinolar ro'yxati uchun /list yuboring.",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove()
        )


async def check_sub_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    obunali = await obuna_tekshir(context.bot, user_id)
    if obunali:
        ism = query.from_user.first_name or "do'stim"
        await query.message.delete()
        await context.bot.send_message(
            chat_id=user_id,
            text=f"✅ Rahmat, {ism}! Obuna tasdiqlandi.\n\n🎬 *KINO BOT* ga xush kelibsiz!\n\nKino raqamini yozing. Ro'yxat uchun /list.",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        await query.answer("❌ Siz hali obuna bo'lmadingiz!", show_alert=True)


async def kino_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    foydalanuvchini_saqlash(update.effective_user)
    user_id = update.effective_user.id

    obunali = await obuna_tekshir(update.get_bot(), user_id)
    if not obunali:
        kanal = CONFIG["majburiy_kanal"]
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("📢 Obuna bo'lish", url=f"https://t.me/{kanal.lstrip('@')}"),
            InlineKeyboardButton("✅ Tekshirish", callback_data="check_sub"),
        ]])
        await update.message.reply_text(
            f"⚠️ Botdan foydalanish uchun kanalga obuna bo'ling:\n{kanal}",
            reply_markup=kb
        )
        return

    text = update.message.text.strip()

    if text == "/list":
        javob = "📋 *Mavjud kinolar:*\n\n"
        for raqam, info in KINOLAR.items():
            nom = info.split("\n")[0][2:]
            belgi = "🎥" if raqam in FILE_IDS else "⏳"
            javob += f"{belgi} `{raqam}` — {nom}\n"
        javob += "\n🎥 video bor  |  ⏳ tez kunda"
        await update.message.reply_text(javob, parse_mode="Markdown")
        return

    if text in KINOLAR:
        malumot = KINOLAR[text]
        if text in FILE_IDS:
            fayl = FILE_IDS[text]
            if fayl["tur"] == "video":
                await update.message.reply_video(video=fayl["file_id"], caption=malumot)
            else:
                await update.message.reply_document(document=fayl["file_id"], caption=malumot)
        else:
            await update.message.reply_text(malumot + "\n\n⏳ Video hali yuklanmagan.")
        return

    await update.message.reply_text(
        "❌ Kino topilmadi.\n\nRaqam yozing yoki /list bilan ro'yxatni ko'ring."
    )


async def video_qabul(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    msg = update.message
    caption = (msg.caption or "").strip()
    if caption not in KINOLAR:
        await msg.reply_text("⚠️ Caption'ga kino raqamini yozing (masalan: 3)")
        return
    if msg.video:
        file_id, tur = msg.video.file_id, "video"
    elif msg.document:
        file_id, tur = msg.document.file_id, "document"
    else:
        return
    FILE_IDS[caption] = {"file_id": file_id, "tur": tur}
    saqlash(FILE_IDS_PATH, FILE_IDS)
    nom = KINOLAR[caption].split("\n")[0]
    await msg.reply_text(f"✅ Saqlandi!\n{nom}\n\nFoydalanuvchilar `{caption}` yuborsа video keladi.", parse_mode="Markdown")

# ===================== ADMIN PANEL =====================

async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Ruxsat yo'q.")
        return
    await update.message.reply_text(
        "👨‍💼 *Admin panel*",
        parse_mode="Markdown",
        reply_markup=admin_reply_klaviatura()
    )
    return ADMIN_MENU


async def admin_klaviatura_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin pastki klaviatura tugmalarini qayta ishlash"""
    if not is_admin(update.effective_user.id):
        return ConversationHandler.END
    text = update.message.text.strip()

    # ---------- video yuklash ----------
    if text == "📹 Video yuklash":
        javob = "📋 *Mavjud kinolar:*\n\n"
        for raqam, info in KINOLAR.items():
            nom = info.split("\n")[0][2:]
            belgi = "🎥" if raqam in FILE_IDS else "⏳"
            javob += f"{belgi} `{raqam}` — {nom}\n"
        javob += "\n\nVideo faylni yuboring, *Caption*'ga kino raqamini yozing.\nMasalan: caption = `3`"
        await update.message.reply_text(javob, parse_mode="Markdown")
        return ConversationHandler.END

    # ---------- kinolar ro'yxati ----------
    if text == "📋 Kinolar ro'yxati":
        javob = "📋 *Kinolar ro'yxati:*\n\n"
        for raqam, info in KINOLAR.items():
            nom = info.split("\n")[0][2:]
            belgi = "🎥" if raqam in FILE_IDS else "⏳"
            javob += f"{belgi} `{raqam}` — {nom}\n"
        javob += "\n🎥 video bor  |  ⏳ tez kunda"
        await update.message.reply_text(javob, parse_mode="Markdown")
        return ConversationHandler.END

    # ---------- statistika ----------
    if text == "📊 Statistika":
        jami_x = sum(u["xabarlar"] for u in USERS.values())
        javob = (
            f"📊 *Bot statistikasi*\n\n"
            f"👥 Foydalanuvchilar: *{len(USERS)}* ta\n"
            f"💬 Jami xabarlar: *{jami_x}* ta\n"
            f"🎬 Kinolar: *{len(KINOLAR)}* ta\n"
            f"🎥 Video yuklangan: *{len(FILE_IDS)}* ta\n"
            f"👨‍💼 Adminlar: *{len(ADMINS)}* ta"
        )
        await update.message.reply_text(javob, parse_mode="Markdown")
        return ConversationHandler.END

    # ---------- foydalanuvchilar ----------
    if text == "👥 Foydalanuvchilar":
        if not USERS:
            await update.message.reply_text("Hali hech kim botdan foydalanmagan.")
            return ConversationHandler.END
        javob = f"👥 *Foydalanuvchilar: {len(USERS)} ta*\n\n"
        for uid, ma in list(USERS.items())[:50]:
            javob += (
                f"👤 {ma['ism']} ({ma['username']})\n"
                f"   🆔 `{uid}` | 💬 {ma['xabarlar']} ta\n"
                f"   🕐 {ma['oxirgi_faollik']}\n\n"
            )
        if len(USERS) > 50:
            javob += f"...va yana {len(USERS)-50} ta"
        if len(javob) > 4000:
            for i in range(0, len(javob), 4000):
                await update.message.reply_text(javob[i:i+4000], parse_mode="Markdown")
        else:
            await update.message.reply_text(javob, parse_mode="Markdown")
        return ConversationHandler.END

    # ---------- obunani o'chirish ----------
    if text == "❌ Obunani o'chirish":
        CONFIG["majburiy_kanal"] = None
        saqlash(CONFIG_PATH, CONFIG)
        await update.message.reply_text("✅ Majburiy obuna o'chirildi.")
        return ConversationHandler.END

    # ---------- multi-step: kino qo'shish ----------
    if text == "🎬 Kino qo'shish":
        await update.message.reply_text(
            "➕ *Kino qo'shish*\n\nYangi kino uchun *raqam* yuboring (masalan: `22`):",
            parse_mode="Markdown", reply_markup=bekor_inline()
        )
        return ADD_MOVIE_NUM

    # ---------- multi-step: kino o'chirish ----------
    if text == "🗑 Kino o'chirish":
        javob = "🗑 *Kino o'chirish*\n\nO'chirmoqchi bo'lgan kino raqamini yuboring:\n\n"
        for raqam, info in KINOLAR.items():
            nom = info.split("\n")[0][2:]
            javob += f"`{raqam}` — {nom}\n"
        await update.message.reply_text(javob, parse_mode="Markdown", reply_markup=bekor_inline())
        return DEL_MOVIE_NUM

    # ---------- multi-step: majburiy obuna ----------
    if text == "📢 Majburiy obuna":
        hozirgi = CONFIG.get("majburiy_kanal") or "o'rnatilmagan"
        await update.message.reply_text(
            f"📢 *Majburiy obuna kanali*\n\nHozirgi: `{hozirgi}`\n\nYangi kanal username'ini yuboring:\nMasalan: `@mening_kanalim`",
            parse_mode="Markdown", reply_markup=bekor_inline()
        )
        return SET_CHANNEL

    # ---------- multi-step: admin qo'shish ----------
    if text == "➕ Admin qo'shish":
        await update.message.reply_text(
            "➕ *Admin qo'shish*\n\nYangi admin Telegram *ID* raqamini yuboring:",
            parse_mode="Markdown", reply_markup=bekor_inline()
        )
        return ADD_ADMIN_ID

    # ---------- multi-step: admin o'chirish ----------
    if text == "➖ Admin o'chirish":
        if len(ADMINS) <= 1:
            await update.message.reply_text("⚠️ Kamida 1 ta admin bo'lishi kerak.")
            return ConversationHandler.END
        javob = "➖ *Admin o'chirish*\n\nO'chirmoqchi bo'lgan admin ID raqamini yuboring:\n\n"
        for aid in ADMINS:
            belgi = "👑" if aid == SUPER_ADMIN_ID else "👨‍💼"
            javob += f"{belgi} `{aid}`\n"
        await update.message.reply_text(javob, parse_mode="Markdown", reply_markup=bekor_inline())
        return DEL_ADMIN_ID

    return ConversationHandler.END


async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if not is_admin(query.from_user.id):
        await query.answer("❌ Ruxsat yo'q", show_alert=True)
        return ConversationHandler.END

    # ---------- statistika ----------
    if data == "stats":
        jami_x = sum(u["xabarlar"] for u in USERS.values())
        text = (
            f"📊 *Bot statistikasi*\n\n"
            f"👥 Foydalanuvchilar: *{len(USERS)}* ta\n"
            f"💬 Jami xabarlar: *{jami_x}* ta\n"
            f"🎬 Kinolar: *{len(KINOLAR)}* ta\n"
            f"🎥 Video yuklangan: *{len(FILE_IDS)}* ta\n"
            f"👨‍💼 Adminlar: *{len(ADMINS)}* ta"
        )
        await query.edit_message_text(text, parse_mode="Markdown",
                                      reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="back")]]))
        return ADMIN_MENU

    # ---------- kinolar ro'yxati ----------
    if data == "list_movies":
        javob = "📋 *Kinolar ro'yxati:*\n\n"
        for raqam, info in KINOLAR.items():
            nom = info.split("\n")[0][2:]
            belgi = "🎥" if raqam in FILE_IDS else "⏳"
            javob += f"{belgi} `{raqam}` — {nom}\n"
        await query.edit_message_text(javob, parse_mode="Markdown",
                                      reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="back")]]))
        return ADMIN_MENU

    # ---------- kino qo'shish ----------
    if data == "add_movie":
        await query.edit_message_text(
            "➕ *Kino qo'shish*\n\nYangi kino uchun *raqam* yuboring (masalan: `22`):",
            parse_mode="Markdown", reply_markup=bekor_inline()
        )
        return ADD_MOVIE_NUM

    # ---------- kino o'chirish ----------
    if data == "del_movie":
        javob = "🗑 *Kino o'chirish*\n\nO'chirmoqchi bo'lgan kino raqamini yuboring:\n\n"
        for raqam, info in KINOLAR.items():
            nom = info.split("\n")[0][2:]
            javob += f"`{raqam}` — {nom}\n"
        await query.edit_message_text(javob, parse_mode="Markdown", reply_markup=bekor_inline())
        return DEL_MOVIE_NUM

    # ---------- majburiy obuna ----------
    if data == "set_channel":
        hozirgi = CONFIG.get("majburiy_kanal") or "o'rnatilmagan"
        await query.edit_message_text(
            f"📢 *Majburiy obuna kanali*\n\nHozirgi: `{hozirgi}`\n\nYangi kanal username'ini yuboring:\nMasalan: `@mening_kanalim`",
            parse_mode="Markdown", reply_markup=bekor_inline()
        )
        return SET_CHANNEL

    if data == "clear_channel":
        CONFIG["majburiy_kanal"] = None
        saqlash(CONFIG_PATH, CONFIG)
        await query.edit_message_text("✅ Majburiy obuna o'chirildi.",
                                      reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="back")]]))
        return ADMIN_MENU

    # ---------- admin qo'shish ----------
    if data == "add_admin":
        await query.edit_message_text(
            "➕ *Admin qo'shish*\n\nYangi admin Telegram *ID* raqamini yuboring:",
            parse_mode="Markdown", reply_markup=bekor_inline()
        )
        return ADD_ADMIN_ID

    # ---------- admin o'chirish ----------
    if data == "del_admin":
        if len(ADMINS) <= 1:
            await query.edit_message_text("⚠️ Kamida 1 ta admin bo'lishi kerak.",
                                          reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="back")]]))
            return ADMIN_MENU
        javob = "➖ *Admin o'chirish*\n\nO'chirmoqchi bo'lgan admin ID raqamini yuboring:\n\n"
        for aid in ADMINS:
            belgi = "👑" if aid == SUPER_ADMIN_ID else "👨‍💼"
            javob += f"{belgi} `{aid}`\n"
        await query.edit_message_text(javob, parse_mode="Markdown", reply_markup=bekor_inline())
        return DEL_ADMIN_ID

    # ---------- adminlar ro'yxati ----------
    if data == "list_admins":
        javob = "👨‍💼 *Adminlar ro'yxati:*\n\n"
        for aid in ADMINS:
            belgi = "👑" if aid == SUPER_ADMIN_ID else "👨‍💼"
            javob += f"{belgi} `{aid}`\n"
        await query.edit_message_text(javob, parse_mode="Markdown",
                                      reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Orqaga", callback_data="back")]]))
        return ADMIN_MENU

    # ---------- orqaga ----------
    if data == "back":
        await query.edit_message_text(
            "👨‍💼 *Admin panel*\n\nNimani boshqarmoqchisiz?",
            parse_mode="Markdown", reply_markup=admin_menyu_inline()
        )
        return ADMIN_MENU

    # ---------- bekor qilish ----------
    if data == "cancel":
        await query.edit_message_text(
            "👨‍💼 *Admin panel*\n\nNimani boshqarmoqchisiz?",
            parse_mode="Markdown", reply_markup=admin_menyu_inline()
        )
        return ADMIN_MENU

    return ADMIN_MENU


# ---- conversation qadamlari ----

async def add_movie_num(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raqam = update.message.text.strip()
    if raqam in KINOLAR:
        await update.message.reply_text(f"⚠️ `{raqam}` raqamli kino allaqachon mavjud. Boshqa raqam yuboring:", parse_mode="Markdown")
        return ADD_MOVIE_NUM
    context.user_data["yangi_kino_raqam"] = raqam
    await update.message.reply_text(
        f"✅ Raqam: `{raqam}`\n\n"
        "Endi kino ma'lumotini yuboring. Namuna:\n\n"
        "`🎬 Kino nomi (yil)\nRejissyor: Ism Familiya\nJanr: Drama\n⭐ IMDb: 8.5`",
        parse_mode="Markdown", reply_markup=bekor_inline()
    )
    return ADD_MOVIE_TEXT


async def add_movie_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raqam = context.user_data.get("yangi_kino_raqam")
    matn = update.message.text.strip()
    KINOLAR[raqam] = matn
    saqlash(KINOLAR_PATH, KINOLAR)
    await update.message.reply_text(
        f"✅ Kino qo'shildi!\n\n`{raqam}` → {matn.split(chr(10))[0]}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Admin panelga", callback_data="back")]])
    )
    return ADMIN_MENU


async def del_movie_num(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raqam = update.message.text.strip()
    if raqam not in KINOLAR:
        await update.message.reply_text(f"❌ `{raqam}` raqamli kino topilmadi. Qaytadan yuboring:", parse_mode="Markdown")
        return DEL_MOVIE_NUM
    nom = KINOLAR[raqam].split("\n")[0]
    del KINOLAR[raqam]
    saqlash(KINOLAR_PATH, KINOLAR)
    if raqam in FILE_IDS:
        del FILE_IDS[raqam]
        saqlash(FILE_IDS_PATH, FILE_IDS)
    await update.message.reply_text(
        f"✅ O'chirildi: {nom}",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Admin panelga", callback_data="back")]])
    )
    return ADMIN_MENU


async def add_admin_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        yangi_id = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Faqat raqam yuboring (Telegram ID):", reply_markup=bekor_inline())
        return ADD_ADMIN_ID
    if yangi_id in ADMINS:
        await update.message.reply_text(f"⚠️ `{yangi_id}` allaqachon admin.", parse_mode="Markdown",
                                         reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Admin panelga", callback_data="back")]]))
        return ADMIN_MENU
    ADMINS.append(yangi_id)
    saqlash(ADMINS_PATH, ADMINS)
    await update.message.reply_text(
        f"✅ Admin qo'shildi: `{yangi_id}`", parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Admin panelga", callback_data="back")]])
    )
    return ADMIN_MENU


async def del_admin_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        aid = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Faqat raqam yuboring:", reply_markup=bekor_inline())
        return DEL_ADMIN_ID
    if aid == SUPER_ADMIN_ID:
        await update.message.reply_text("❌ Asosiy adminni o'chirib bo'lmaydi.", reply_markup=bekor_inline())
        return DEL_ADMIN_ID
    if aid not in ADMINS:
        await update.message.reply_text(f"❌ `{aid}` admin ro'yxatida yo'q.", parse_mode="Markdown", reply_markup=bekor_inline())
        return DEL_ADMIN_ID
    ADMINS.remove(aid)
    saqlash(ADMINS_PATH, ADMINS)
    await update.message.reply_text(
        f"✅ Admin o'chirildi: `{aid}`", parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Admin panelga", callback_data="back")]])
    )
    return ADMIN_MENU


async def set_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    kanal = update.message.text.strip()
    if not kanal.startswith("@"):
        await update.message.reply_text("❌ Kanal @ bilan boshlanishi kerak. Masalan: `@mening_kanalim`",
                                         parse_mode="Markdown", reply_markup=bekor_inline())
        return SET_CHANNEL
    CONFIG["majburiy_kanal"] = kanal
    saqlash(CONFIG_PATH, CONFIG)
    await update.message.reply_text(
        f"✅ Majburiy obuna kanali o'rnatildi: `{kanal}`\n\n"
        "⚠️ Bot kanalda *Administrator* bo'lishi kerak!",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Admin panelga", callback_data="back")]])
    )
    return ADMIN_MENU


async def users_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ Ruxsat yo'q.")
        return
    if not USERS:
        await update.message.reply_text("Hali hech kim botdan foydalanmagan.")
        return
    javob = f"👥 Foydalanuvchilar: {len(USERS)} ta\n\n"
    for uid, ma in list(USERS.items())[:50]:
        javob += (
            f"👤 {ma['ism']} ({ma['username']})\n"
            f"   🆔 `{uid}` | 💬 {ma['xabarlar']} ta xabar\n"
            f"   🕐 {ma['oxirgi_faollik']}\n\n"
        )
    if len(USERS) > 50:
        javob += f"...va yana {len(USERS)-50} ta foydalanuvchi"
    if len(javob) > 4000:
        for i in range(0, len(javob), 4000):
            await update.message.reply_text(javob[i:i+4000], parse_mode="Markdown")
    else:
        await update.message.reply_text(javob, parse_mode="Markdown")


# ===================== APP =====================

app = ApplicationBuilder().token(TOKEN).post_init(post_init).build()

admin_tugma_filter = filters.TEXT & ~filters.COMMAND & filters.Regex(
    "^(" + "|".join(t.replace("+", r"\+") for t in ADMIN_TUGMALAR) + ")$"
)

admin_conv = ConversationHandler(
    entry_points=[
        CommandHandler("admin", admin_cmd),
        MessageHandler(admin_tugma_filter, admin_klaviatura_handler),
    ],
    states={
        ADMIN_MENU:     [CallbackQueryHandler(admin_callback),
                         MessageHandler(admin_tugma_filter, admin_klaviatura_handler)],
        ADD_MOVIE_NUM:  [MessageHandler(filters.TEXT & ~filters.COMMAND, add_movie_num),
                         CallbackQueryHandler(admin_callback)],
        ADD_MOVIE_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_movie_text),
                         CallbackQueryHandler(admin_callback)],
        DEL_MOVIE_NUM:  [MessageHandler(filters.TEXT & ~filters.COMMAND, del_movie_num),
                         CallbackQueryHandler(admin_callback)],
        ADD_ADMIN_ID:   [MessageHandler(filters.TEXT & ~filters.COMMAND, add_admin_id),
                         CallbackQueryHandler(admin_callback)],
        DEL_ADMIN_ID:   [MessageHandler(filters.TEXT & ~filters.COMMAND, del_admin_id),
                         CallbackQueryHandler(admin_callback)],
        SET_CHANNEL:    [MessageHandler(filters.TEXT & ~filters.COMMAND, set_channel),
                         CallbackQueryHandler(admin_callback)],
    },
    fallbacks=[
        CommandHandler("admin", admin_cmd),
        MessageHandler(admin_tugma_filter, admin_klaviatura_handler),
    ],
    per_message=False,
)

app.add_handler(admin_conv)
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("users", users_cmd))
app.add_handler(CallbackQueryHandler(check_sub_callback, pattern="^check_sub$"))
app.add_handler(MessageHandler(filters.VIDEO | filters.Document.ALL, video_qabul))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, kino_handler))

print("Bot ishladi...")
app.run_polling()
