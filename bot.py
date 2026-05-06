import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.constants import ParseMode
from telegram.error import BadRequest, TelegramError

# ================= CONFIGURATION =================
# Aapki Nayi API Token
BOT_TOKEN = "8525888846:AAH2grDVKWbvJ5mYb8sbZ9s7l8tdoL1p3Pc"

# Apne channels ke username yahan likhein (@ ke saath)
CHANNELS = ["@channel_username1", "@channel_username2", "@channel_username3"]

# Unlock hone wala final link
FINAL_LINK = "https://t.me/your_destination_link"

# Banner Image (Professional dikhne ke liye)
BANNER_URL = "https://graph.org/file/6c859d042629b35b6c8f9.jpg" 
# =================================================

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO
)

async def check_membership(user_id, context: ContextTypes.DEFAULT_TYPE):
    """Check karta hai ki user ne kaunse channels join nahi kiye."""
    unjoined = []
    for channel in CHANNELS:
        try:
            member = await context.bot.get_chat_member(chat_id=channel, user_id=user_id)
            if member.status in ['left', 'kicked', 'restricted']:
                unjoined.append(channel)
        except Exception:
            # Agar bot admin nahi hai ya channel galat hai
            unjoined.append(channel)
    return unjoined

def create_keyboard(unjoined_list):
    """2-column layout mein buttons banata hai."""
    buttons = []
    for i in range(0, len(unjoined_list), 2):
        row = []
        ch1 = unjoined_list[i]
        row.append(InlineKeyboardButton(f"📢 Join Channel", url=f"https://t.me/{ch1.replace('@', '')}"))
        if i + 1 < len(unjoined_list):
            ch2 = unjoined_list[i+1]
            row.append(InlineKeyboardButton(f"📢 Join Channel", url=f"https://t.me/{ch2.replace('@', '')}"))
        buttons.append(row)
    
    # Try Again Button
    buttons.append([InlineKeyboardButton("🔄 TRY AGAIN", callback_data="check_status")])
    return InlineKeyboardMarkup(buttons)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Jab user /start dabaye."""
    user = update.effective_user
    unjoined = await check_membership(user.id, context)

    if not unjoined:
        await update.message.reply_text(
            f"<b>✅ Access Granted, {user.first_name}!</b>\n\nAapka link niche taiyar hai:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🚀 Open Link", url=FINAL_LINK)]]),
            parse_mode=ParseMode.HTML
        )
        return

    welcome_text = (
        f"👋 <b>Hello {user.first_name}!</b>\n\n"
        "👉 Access pane ke liye niche diye gaye sabhi channels join karo. "
        "Uske baad <b>TRY AGAIN</b> par click karein."
    )

    await update.message.reply_photo(
        photo=BANNER_URL,
        caption=welcome_text,
        reply_markup=create_keyboard(unjoined),
        parse_mode=ParseMode.HTML
    )

async def verify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """TRY AGAIN button click logic."""
    query = update.callback_query
    user_id = query.from_user.id
    
    unjoined = await check_membership(user_id, context)

    if not unjoined:
        # User ne sab join kar liya
        await query.edit_message_caption(
            caption="<b>✅ Access Granted 🔓</b>\n\nDhanyawad join karne ke liye! Aapka content niche hai:",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🚀 Unlock Content", url=FINAL_LINK)]]),
            parse_mode=ParseMode.HTML
        )
    else:
        # Kuch channels baki hain
        try:
            await query.answer("❌ Sabhi channels join karein!", show_alert=True)
            
            # Message update with only remaining channels
            await query.edit_message_caption(
                caption="⚠️ <b>Aapne sabhi channels join nahi kiye!</b>\n\nBache huye channels join karke phir se try karein.",
                reply_markup=create_keyboard(unjoined),
                parse_mode=ParseMode.HTML
            )
        except BadRequest:
            # Agar user ne bina join kiye baar baar click kiya (message change nahi hua)
            pass

if __name__ == '__main__':
    # Application launch
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(verify, pattern="check_status"))

    print("--- BOT IS LIVE ---")
    app.run_polling()
