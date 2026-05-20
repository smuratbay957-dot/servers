import json, os, random, time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8907446962:AAFoWSaWE_J0_cPl8Cvmf8MwCNvKxvx58qc"
WEB_URL = "https://zxmax.smuratbay957.workers.dev/zxmax/"
ADMIN_ID = 6154610636
DATA_FILE = "users.json"

FIREBASE_OK = False
try:
    from firebase_client import get_user_by_username, update_user_coins
    FIREBASE_OK = True
except:
    pass

if os.name != "nt":
    import warnings
    warnings.filterwarnings("ignore", message=".*proxy.*", module="httpx")

def load_users():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_users(users):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

def get_user(users, user_id):
    for u in users:
        if u["id"] == user_id:
            return u
    return None

def web_btn():
    return InlineKeyboardMarkup([[InlineKeyboardButton("zxmax web", web_app=WebAppInfo(url=WEB_URL))]])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users = load_users()
    existing = get_user(users, user.id)
    if existing and existing.get("name"):
        coins = existing.get("coins", 0)
        await update.message.reply_text(
            f"Xush kelibsiz, {existing['name']}! 👋\n💰 Bot balansi: {coins} ◎",
            reply_markup=web_btn(),
        )
        return
    context.user_data["awaiting_name"] = True
    await update.message.reply_text("Ismingizni yozing:")

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users = load_users()
    u = get_user(users, user.id)
    if not u:
        await update.message.reply_text("Avval /start ni bosing!")
        return
    await update.message.reply_text(f"💰 {u.get('name')}: {u.get('coins', 0)} ◎ (bot)", reply_markup=web_btn())

async def coin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users = load_users()
    u = get_user(users, user.id)
    if not u:
        await update.message.reply_text("Avval /start ni bosing!")
        return
    now = time.time()
    last = u.get("last_coin", 0)
    if now - last < 300:
        left = int(300 - (now - last))
        await update.message.reply_text(f"Kuting {left} soniya ⏳", reply_markup=web_btn())
        return
    amount = random.randint(1, 10)
    u["coins"] = u.get("coins", 0) + amount
    u["last_coin"] = now
    save_users(users)
    await update.message.reply_text(f"🎉 +{amount} ◎! Jami: {u['coins']} ◎", reply_markup=web_btn())

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users = load_users()
    u = get_user(users, user.id)
    if not u:
        await update.message.reply_text("Avval /start ni bosing!")
        return
    name = u.get("name", "?")
    coins = u.get("coins", 0)
    username = f"@{user.username}" if user.username else "yo'q"
    zx = u.get("zxmax_user", "ulanmagan")
    await update.message.reply_text(
        f"👤 <b>Profil</b>\n\n"
        f"Ism: {name}\n"
        f"Username: {username}\n"
        f"ID: <code>{user.id}</code>\n"
        f"💰 Bot: {coins} ◎\n"
        f"🌐 zxmax: {zx}",
        parse_mode="HTML",
        reply_markup=web_btn(),
    )

async def link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not FIREBASE_OK:
        await update.message.reply_text("Firebase ulanmagan! service_account.json kerak.")
        return
    args = context.args
    if not args:
        await update.message.reply_text("/link <zxmax_username>\nMisol: /link aziko")
        return
    zx_username = args[0].lower()
    zx_user = get_user_by_username(zx_username)
    if not zx_user:
        await update.message.reply_text(f"❌ '{zx_username}' zxmax da topilmadi!")
        return
    users = load_users()
    u = get_user(users, update.effective_user.id)
    if not u:
        await update.message.reply_text("Avval /start ni bosing!")
        return
    u["zxmax_user"] = zx_username
    u["zxmax_uid"] = zx_user["id"]
    save_users(users)
    await update.message.reply_text(f"✅ {zx_username} ga bog'landingiz!", reply_markup=web_btn())

async def zxbal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not FIREBASE_OK:
        await update.message.reply_text("Firebase ulanmagan!")
        return
    users = load_users()
    u = get_user(users, update.effective_user.id)
    if not u or not u.get("zxmax_uid"):
        await update.message.reply_text("Avval /link <username> bilan bog'lanishingiz kerak!")
        return
    zx_user = get_user_by_username(u["zxmax_user"])
    if not zx_user:
        await update.message.reply_text("zxmax foydalanuvchisi topilmadi. Qayta /link qiling.")
        return
    coins = zx_user.get("coins", 0)
    name = zx_user.get("name", u["zxmax_user"])
    await update.message.reply_text(f"🌐 {name}: {coins} ◎ (zxmax)", reply_markup=web_btn())

async def zxget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not FIREBASE_OK:
        await update.message.reply_text("Firebase ulanmagan!")
        return
    users = load_users()
    u = get_user(users, update.effective_user.id)
    if not u or not u.get("zxmax_uid"):
        await update.message.reply_text("Avval /link <username> bilan bog'lanishingiz kerak!")
        return
    args = context.args
    if not args:
        await update.message.reply_text("/zxget <miqdor>\nMisol: /zxget 50")
        return
    try:
        amount = int(args[0])
    except:
        await update.message.reply_text("Miqdor son bo'lishi kerak!")
        return
    if amount <= 0:
        await update.message.reply_text("Miqdor 0 dan katta bo'lishi kerak!")
        return
    zx_user = get_user_by_username(u["zxmax_user"])
    if not zx_user:
        await update.message.reply_text("zxmax foydalanuvchisi topilmadi!")
        return
    zx_coins = zx_user.get("coins", 0)
    if zx_coins < amount:
        await update.message.reply_text(f"zxmax da yetarli tanga yo'q! ({zx_coins} ◎)")
        return
    ok = update_user_coins(zx_user["id"], -amount)
    if not ok:
        await update.message.reply_text("Xatolik yuz berdi!")
        return
    u["coins"] = u.get("coins", 0) + amount
    save_users(users)
    await update.message.reply_text(f"✅ {amount} ◎ zxmax dan bot ga ko'chirildi!", reply_markup=web_btn())

async def zxsend(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not FIREBASE_OK:
        await update.message.reply_text("Firebase ulanmagan!")
        return
    users = load_users()
    u = get_user(users, update.effective_user.id)
    if not u or not u.get("zxmax_uid"):
        await update.message.reply_text("Avval /link <username> bilan bog'lanishingiz kerak!")
        return
    args = context.args
    if not args:
        await update.message.reply_text("/zxsend <miqdor>\nMisol: /zxsend 50")
        return
    try:
        amount = int(args[0])
    except:
        await update.message.reply_text("Miqdor son bo'lishi kerak!")
        return
    if amount <= 0:
        await update.message.reply_text("Miqdor 0 dan katta bo'lishi kerak!")
        return
    bot_coins = u.get("coins", 0)
    if bot_coins < amount:
        await update.message.reply_text(f"Bot da yetarli tanga yo'q! ({bot_coins} ◎)")
        return
    ok = update_user_coins(u["zxmax_uid"], amount)
    if not ok:
        await update.message.reply_text("Xatolik yuz berdi!")
        return
    u["coins"] = bot_coins - amount
    save_users(users)
    await update.message.reply_text(f"✅ {amount} ◎ bot dan zxmax ga ko'chirildi!", reply_markup=web_btn())

async def addcoins(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("Faqat admin uchun!")
        return
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("/addcoins <id> <miqdor>")
        return
    try:
        target_id = int(args[0])
        amount = int(args[1])
    except:
        await update.message.reply_text("ID va miqdor son bo'lishi kerak!")
        return
    users = load_users()
    u = get_user(users, target_id)
    if not u:
        await update.message.reply_text("Foydalanuvchi topilmadi!")
        return
    u["coins"] = u.get("coins", 0) + amount
    save_users(users)
    await update.message.reply_text(f"✅ {u['name']} ga +{amount} ◎. Yangi: {u['coins']} ◎")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if context.user_data.get("awaiting_name"):
        name = update.message.text.strip()
        if not name:
            await update.message.reply_text("Ismni kiriting:")
            return
        users = load_users()
        users = [u for u in users if u["id"] != user.id]
        users.append({"id": user.id, "name": name, "username": user.username, "coins": 0, "last_coin": 0})
        save_users(users)
        context.user_data["awaiting_name"] = False
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=f"Yangi foydalanuvchi:\nID: {user.id}\nIsm: {name}\nUsername: @{user.username if user.username else 'yoq'}",
        )
        await update.message.reply_text(f"Rahmat, {name}! ✅", reply_markup=web_btn())
        return
    users = load_users()
    u = get_user(users, user.id)
    if u:
        await update.message.reply_text(f"💰 {u['name']}: {u.get('coins', 0)} ◎", reply_markup=web_btn())
    else:
        await update.message.reply_text("/start ni bosing", reply_markup=web_btn())

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("bal", balance))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("coin", coin))
    app.add_handler(CommandHandler("profile", profile))
    app.add_handler(CommandHandler("link", link))
    app.add_handler(CommandHandler("zxbal", zxbal))
    app.add_handler(CommandHandler("zxget", zxget))
    app.add_handler(CommandHandler("zxsend", zxsend))
    app.add_handler(CommandHandler("addcoins", addcoins))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Bot ishga tushdi...")
    app.run_polling()

if __name__ == "__main__":
    main()
