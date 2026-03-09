import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from telegram.error import TelegramError

# ------------------ CONFIGURATION ------------------
BOT_TOKEN = "8158710190:AAHS6HwkAD-zYIpQQgw6ifcwRTsxBuXbQus"
GROUP_ID = -5043234844  # your group chat ID (where screenshots are forwarded)

# Replace with your actual channel IDs (numeric, including -100 prefix)
CHANNEL_1_ID = -1003440091233  # First private channel ID
CHANNEL_2_ID = -1003709131552  # Second private channel ID

IMAGE_URL = "https://i.ibb.co/your-image.jpg"  # DIRECT image URL!
# ---------------------------------------------------

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

awaiting_screenshot = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message with join buttons and Verify."""
    keyboard = [
        [
            InlineKeyboardButton("Join Channel 1", url="https://t.me/+C-rX3iYCTVIxYWFl"),
            InlineKeyboardButton("Join Channel 2", url="https://t.me/+jwVg7SM3mHxkOGY1"),
        ],
        [InlineKeyboardButton("Verify ✅", callback_data="verify")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "Please join the channels below, then click Verify ✅:",
        reply_markup=reply_markup,
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "verify":
        user_id = query.from_user.id
        # Check membership in both channels
        try:
            member1 = await context.bot.get_chat_member(chat_id=CHANNEL_1_ID, user_id=user_id)
            member2 = await context.bot.get_chat_member(chat_id=CHANNEL_2_ID, user_id=user_id)
        except TelegramError as e:
            logger.error(f"Error checking membership: {e}")
            await query.message.reply_text(
                "⚠️ Could not verify channel membership. Please try again later or contact support."
            )
            return

        # Check if user is a member (status in ['creator', 'administrator', 'member'])
        if member1.status not in ['creator', 'administrator', 'member'] or \
           member2.status not in ['creator', 'administrator', 'member']:
            # Not a member of one or both channels
            await query.message.reply_text(
                "❌ You haven't joined both channels yet!\n"
                "Please join both channels using the buttons above, then click Verify again."
            )
            return

        # User is a member – proceed to the next page
        keyboard = [[InlineKeyboardButton("DONE ✅", callback_data="done")]]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await query.message.reply_photo(
            photo=IMAGE_URL,
            caption="YOUTUBE 1MONTH PREMIUM PRICE 10 RUPEES",
            reply_markup=reply_markup,
        )
        # Optionally delete the original message to keep chat clean
        # await query.message.delete()

    elif query.data == "done":
        user_id = query.from_user.id
        awaiting_screenshot[user_id] = True
        await query.message.reply_text(
            "SEND THE SCREENSHOT OF PAYMENT 💰\n(Please send the payment proof as a photo.)"
        )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not awaiting_screenshot.get(user_id):
        return

    photo_file = await update.message.photo[-1].get_file()
    username = update.effective_user.username or update.effective_user.first_name
    user_identifier = f"@{username}" if update.effective_user.username else username

    await context.bot.send_photo(
        chat_id=GROUP_ID,
        photo=photo_file.file_id,
        caption=f"Payment screenshot from {user_identifier} (ID: {user_id})",
    )

    await update.message.reply_text(
        "AAP KO AAP KA YOUTUBE PREMIUM 1HR KE UNDER SEND KAR DE YA JAAYE GAA ✅"
    )
    awaiting_screenshot.pop(user_id, None)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if awaiting_screenshot.get(user_id):
        await update.message.reply_text("Please send the payment screenshot as a PHOTO.")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("Bot started...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
