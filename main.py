import os
import logging
import threading
from flask import Flask
from telegram import Update, LabeledPrice
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    PreCheckoutQueryHandler, ContextTypes, filters
)

BOT_TOKEN = os.environ["BOT_TOKEN"]
OWNER_ID = 6497825666

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
credits = {}
photos = {}

@app.route("/")
def home():
    return "Kanekii AI Bot is running!"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id == OWNER_ID:
        await update.message.reply_text(
            "Привіт, власнику Kanekii AI Bot! 👑\n"
            "Для тебе всі функції безкоштовні.\n"
            "Надішли фотографію."
        )
    else:
        await update.message.reply_text(
            "Привіт! Це Kanekii AI Bot 🤖\n\n"
            "5 відео коштують 15 ⭐\n"
            "Натисни /buy для покупки."
        )

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_invoice(
        chat_id=update.effective_chat.id,
        title="5 відео Kanekii AI",
        description="Пакет із 5 генерацій відео",
        payload="video_pack_5",
        provider_token="",
        currency="XTR",
        prices=[LabeledPrice("5 відео", 15)]
    )

async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)

async def paid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    credits[user_id] = credits.get(user_id, 0) + 5
    await update.message.reply_text(
        "Оплату отримано! ⭐\n"
        "Тобі нараховано 5 генерацій."
    )

async def photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    photos[user_id] = update.message.photo[-1].file_id
    await update.message.reply_text(
        "Фото отримано! 📸\n"
        "Тепер напиши, що має відбуватися на відео."
    )

async def description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id != OWNER_ID and credits.get(user_id, 0) < 1:
        await update.message.reply_text(
            "У тебе немає генерацій.\n"
            "Купити 5 відео за 15 ⭐ — /buy"
        )
        return

    if user_id not in photos:
        await update.message.reply_text("Спочатку надішли фотографію 📸")
        return

    await update.message.reply_text(
        "Фото й опис отримані! 🎬\n"
        "Наступний крок — підключення AI-сервісу "
        "для створення відео."
    )

def run_web():
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))

def main():
    threading.Thread(target=run_web, daemon=True).start()

    bot = Application.builder().token(BOT_TOKEN).build()
    bot.add_handler(CommandHandler("start", start))
    bot.add_handler(CommandHandler("buy", buy))
    bot.add_handler(PreCheckoutQueryHandler(precheckout))
    bot.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, paid))
    bot.add_handler(MessageHandler(filters.PHOTO, photo))
    bot.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, description))

    bot.run_polling()

if __name__ == "__main__":
    main()
  
