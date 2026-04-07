# ===== PART 1 : IMPORTS + DATABASE + BASIC SYSTEM =====

import requests
import re
import time
import os
import sqlite3
from datetime import date, datetime, time as dtime

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
    CallbackQueryHandler
)

# ===== BOT CONFIG =====

TOKEN = "8766609754:AAG375Bf9vEhzkR8JMg5ETwwXWbh4kL06n8"

API = "https://ayaanmods.site/number.php?key=annonymous&number="

OWNER_ID = 8372658770
LOG_GROUP_ID = -1003720273233


# ===== DATABASE =====

db = sqlite3.connect("bot.db")
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS premium(
id INTEGER PRIMARY KEY
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS banned(
id INTEGER PRIMARY KEY
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS stats(
searches INTEGER
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS daily(
user INTEGER,
date TEXT,
count INTEGER
)
""")

db.commit()


# ===== MEMORY VARIABLES =====

start_time = time.time()
last_search = {}
cache = {}


# ===== DATABASE CHECK FUNCTIONS =====

def is_premium(uid):

    r = cursor.execute(
        "SELECT id FROM premium WHERE id=?",
        (uid,)
    ).fetchone()

    return r is not None


def is_banned(uid):

    r = cursor.execute(
        "SELECT id FROM banned WHERE id=?",
        (uid,)
    ).fetchone()

    return r is not None


def get_total_users():

    r = cursor.execute(
        "SELECT COUNT(*) FROM users"
    ).fetchone()

    return r[0]


def get_total_search():

    r = cursor.execute(
        "SELECT searches FROM stats"
    ).fetchone()

    if r is None:
        cursor.execute("INSERT INTO stats VALUES (0)")
        db.commit()
        return 0

    return r[0]


# ===== START COMMAND =====

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user
    uid = user.id

    cursor.execute(
        "INSERT OR IGNORE INTO users(id) VALUES(?)",
        (uid,)
    )

    db.commit()

    try:
        await context.bot.send_message(
            LOG_GROUP_ID,
            f"""🆕 NEW USER

Name : {user.first_name}
ID : {uid}
Username : @{user.username}
Time : {datetime.now()}"""
        )
    except:
        pass


# ===== USER BUTTONS =====

    member_buttons = [

        [InlineKeyboardButton("🔎 Search", callback_data="search")],

        [
            InlineKeyboardButton("📊 Balance", callback_data="balance"),
            InlineKeyboardButton("ℹ️ Help", callback_data="help")
        ],

        [
            InlineKeyboardButton("🟢 Ping", callback_data="ping"),
            InlineKeyboardButton("⏱ Uptime", callback_data="uptime")
        ],

        [
            InlineKeyboardButton("👤 Owner", url="https://t.me/ZZORVYN")
        ]

    ]


# ===== OWNER BUTTONS =====

    owner_buttons = [

        [
            InlineKeyboardButton("👥 Users", callback_data="users"),
            InlineKeyboardButton("📈 Stats", callback_data="stats")
        ],

        [
            InlineKeyboardButton("⭐ Premium Users", callback_data="premium_users")
        ],

        [
            InlineKeyboardButton("➕ Add Premium", callback_data="addpremium_btn"),
            InlineKeyboardButton("➖ Remove Premium", callback_data="removepremium_btn")
        ],

        [
            InlineKeyboardButton("📢 Broadcast", callback_data="broadcast")
        ],

        [
            InlineKeyboardButton("🚫 Ban", callback_data="ban"),
            InlineKeyboardButton("✅ Unban", callback_data="unban")
        ],

        [
            InlineKeyboardButton("🔄 Restart", callback_data="restart")
        ]

    ]

    keyboard = member_buttons

    if uid == OWNER_ID:
        keyboard += owner_buttons


# ===== START MESSAGE =====

    text = f"""
╭━━━〔 🤖 NUMBER LOOKUP BOT 〕━━━╮

  Hi <a href="tg://user?id={user.id}">{user.first_name}</a> 👋
💠 This bot is completely free to use
🔎 Search mobile number information
⚡ Fast and simple results

👤 Owner : Ƶσʀν𝚈ηメ

━━━━━━━━━━━━━━━━━━━━

Send:
/num 9876543210 or 9876543210
"""

    await update.message.reply_text(
    text,
    reply_markup=InlineKeyboardMarkup(keyboard),
    parse_mode="HTML"
)


# ===== BUTTON HANDLER =====

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    uid = query.from_user.id

    await query.answer()


    if query.data == "search":

        await query.message.reply_text(
            "Send 10 digit number to search"
        )


    elif query.data == "help":

        await query.message.reply_text(
            "Send /num 9876543210 or just number"
        )


    elif query.data == "ping":

        await query.message.reply_text(
            "Pong 🟢"
        )


    elif query.data == "uptime":

        up = int(time.time() - start_time)

        await query.message.reply_text(
            f"Uptime: {up} sec"
        )


    elif query.data == "balance":

        today = str(date.today())

        r = cursor.execute(
            "SELECT count FROM daily WHERE user=? AND date=?",
            (uid, today)
        ).fetchone()

        if r is None:
            remain = 5
        else:
            remain = 5 - r[0]

        await query.message.reply_text(
            f"Remaining searches: {remain}"
        )


    elif query.data == "users":

        if uid != OWNER_ID:
            await query.message.reply_text("ONLY FOR OWNER")
            return

        total = get_total_users()

        await query.message.reply_text(
            f"Total users: {total}"
        )


    elif query.data == "stats":

        if uid != OWNER_ID:
            await query.message.reply_text("ONLY FOR OWNER")
            return

        total = get_total_search()

        await query.message.reply_text(
            f"Total searches: {total}"
        )


    elif query.data == "premium_users":

        if uid != OWNER_ID:
            await query.message.reply_text("ONLY FOR OWNER")
            return

        rows = cursor.execute(
            "SELECT id FROM premium"
        ).fetchall()

        if not rows:
            await query.message.reply_text("No premium users")
            return

        msg = "⭐ Premium Users\n\n"

        for r in rows:
            msg += f"{r[0]}\n"

        await query.message.reply_text(msg)


# ===== PART 2 : SEARCH SYSTEM + COOLDOWN + VALIDATION =====


async def num(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user
    uid = user.id

    if is_banned(uid):

        await update.message.reply_text("❌ You are banned from using this bot.")
        return


    now = time.time()

    if uid in last_search:

        diff = now - last_search[uid]

        if diff < 30:

            wait = int(30 - diff)

            await update.message.reply_text(
                f"⏳ Please wait {wait} seconds before next search"
            )

            return


    last_search[uid] = now


# ===== DAILY LIMIT SYSTEM =====

    today = str(date.today())

    r = cursor.execute(
        "SELECT count FROM daily WHERE user=? AND date=?",
        (uid, today)
    ).fetchone()


    if r is None:

        cursor.execute(
            "INSERT INTO daily VALUES(?,?,?)",
            (uid, today, 0)
        )

        db.commit()

        count = 0

    else:

        count = r[0]


    if count >= 5 and uid != OWNER_ID and not is_premium(uid):

        await update.message.reply_text(
            "❌ Daily limit reached (5 searches)"
        )

        return


    cursor.execute(
        "UPDATE daily SET count=count+1 WHERE user=? AND date=?",
        (uid, today)
    )

    db.commit()


# ===== NUMBER GET =====

    if len(context.args) == 0:

        await update.message.reply_text(
            "Example:\n/num 9876543210"
        )

        return


    number = context.args[0]


# ===== SEARCHING MESSAGE =====

    await update.message.reply_text("🔎 Searching...")


# ===== CACHE CHECK =====

    if number in cache:

        msg = cache[number]

    else:

        try:

            r = requests.get(API + number)

            data = r.json()

        except:

            await update.message.reply_text(
                "⚠️ API Error"
            )

            return


        results = data.get("result", [])


# ===== RESULT FORMAT =====

        msg = f"""
╭━━━〔 🔎 NUMBER LOOKUP 〕━━━╮

📱 Search Number
{number}

━━━━━━━━━━━━━━━━━━━━
"""


        alt_numbers = []


        for d in results:

            mobile = d.get("mobile")

            if mobile != number:
                alt_numbers.append(mobile)


            msg += f"""
👤 Name      : {d.get('name')}
👨 Father    : {d.get('father_name')}
📞 Mobile    : {mobile}
📍 Address   : {d.get('address')}
🌐 Circle    : {d.get('circle')}
🆔 ID        : {d.get('id')}

━━━━━━━━━━━━━━━━━━━━
"""


# ===== ALTERNATIVE NUMBERS ====

        msg += "\n📱 Alternative Numbers\n\n"

        if alt_numbers:
            for n in set(alt_numbers):
                msg += f"{n}\n"
        else:
            msg += "No alternative numbers found\n"

        msg += "\nSUPPORT BOT :- @ZORVYNBOT"

        cache[number] = msg



# ===== RESULT BUTTON =====

    keyboard = [
        [
            InlineKeyboardButton(
                "📊 Balance",
                callback_data="balance"
            ),
            InlineKeyboardButton(
                "👤 Owner",
                url="https://t.me/ZZORVYN"
            )
        ]
    ]


    await update.message.reply_text(
        msg,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# ===== SEARCH STATS =====

    cursor.execute(
        "INSERT OR IGNORE INTO stats VALUES(0)"
    )

    cursor.execute(
        "UPDATE stats SET searches=searches+1"
    )

    db.commit()


# ===== SEARCH LOG =====

    try:

        await context.bot.send_message(
            LOG_GROUP_ID,
            f"""🔎 SEARCH LOG

User : {user.first_name}
ID : {uid}
Number : {number}
Time : {datetime.now()}"""
        )

    except:

        pass


# ===== AUTO NUMBER DETECT =====

async def auto(update: Update, context: ContextTypes.DEFAULT_TYPE):

    txt = update.message.text.strip()


    if re.fullmatch(r"\d{10}", txt):

        context.args = [txt]

        await num(update, context)


    else:

        await update.message.reply_text(
            "❌ Please send a valid 10 digit mobile number"
        )


# ===== PART 3 : PREMIUM + ADMIN + BOT START =====


# ===== ADD PREMIUM =====

async def addpremium(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != OWNER_ID:
        return

    uid = int(context.args[0])

    cursor.execute(
        "INSERT OR IGNORE INTO premium VALUES(?)",
        (uid,)
    )

    db.commit()

    await update.message.reply_text(
        "⭐ User added to premium"
    )

    try:

        await context.bot.send_message(
            uid,
            "⭐ Congratulations!\n\nYou are now a Premium Member.\nUnlimited searches unlocked."
        )

    except:
        pass

    await context.bot.send_message(
        LOG_GROUP_ID,
        f"""⭐ PREMIUM ADDED

User : {uid}
Time : {datetime.now()}"""
    )


# ===== REMOVE PREMIUM =====

async def removepremium(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != OWNER_ID:
        return

    uid = int(context.args[0])

    cursor.execute(
        "DELETE FROM premium WHERE id=?",
        (uid,)
    )

    db.commit()

    await update.message.reply_text(
        "❌ Premium removed"
    )

    await context.bot.send_message(
        LOG_GROUP_ID,
        f"""❌ PREMIUM REMOVED

User : {uid}
Time : {datetime.now()}"""
    )


# ===== BAN USER =====

async def ban(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != OWNER_ID:
        return

    uid = int(context.args[0])

    cursor.execute(
        "INSERT OR IGNORE INTO banned VALUES(?)",
        (uid,)
    )

    db.commit()

    await update.message.reply_text("🚫 User banned")

    await context.bot.send_message(
        LOG_GROUP_ID,
        f"""🚫 USER BANNED

User : {uid}
Time : {datetime.now()}"""
    )


# ===== UNBAN USER =====

async def unban(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != OWNER_ID:
        return

    uid = int(context.args[0])

    cursor.execute(
        "DELETE FROM banned WHERE id=?",
        (uid,)
    )

    db.commit()

    await update.message.reply_text("✅ User unbanned")

    await context.bot.send_message(
        LOG_GROUP_ID,
        f"""✅ USER UNBANNED

User : {uid}
Time : {datetime.now()}"""
    )


# ===== BROADCAST =====

async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):

    if update.effective_user.id != OWNER_ID:
        return

    msg = " ".join(context.args)

    users = cursor.execute(
        "SELECT id FROM users"
    ).fetchall()

    sent = 0
    failed = 0

    for u in users:

        try:

            await context.bot.send_message(
                u[0],
                msg
            )

            sent += 1

        except:

            failed += 1

    await update.message.reply_text(
        f"""📢 Broadcast Completed

Sent : {sent}
Failed : {failed}
Total Users : {len(users)}"""
    )


# ===== DAILY REPORT =====

async def daily_report(context: ContextTypes.DEFAULT_TYPE):

    total_users = get_total_users()
    total_search = get_total_search()

    try:

        await context.bot.send_message(
            LOG_GROUP_ID,
            f"""📊 DAILY REPORT

Users : {total_users}
Searches : {total_search}
Time : {datetime.now()}"""
        )

    except:
        pass


# ===== BOT START =====

app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("num", num))
app.add_handler(CommandHandler("broadcast", broadcast))
app.add_handler(CommandHandler("ban", ban))
app.add_handler(CommandHandler("unban", unban))
app.add_handler(CommandHandler("addpremium", addpremium))
app.add_handler(CommandHandler("removepremium", removepremium))

app.add_handler(CallbackQueryHandler(buttons))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto))

app.job_queue.run_daily(
    daily_report,
    time=dtime(23, 59)
)

print("Bot Running...")

app.run_polling()
