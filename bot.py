import os
import asyncio
import threading
from flask import Flask
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from google import genai

# توکن ها از تنظیمات سرور خونده میشن، دیگه داخل فایل نیستن
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# فقط این آیدی اجازه استفاده داره
ALLOWED_USER_ID = 116430854

client = genai.Client(api_key=GEMINI_API_KEY)

# سرور کوچیک برای اینکه رندر فکر کنه پورت بازه و Live بمونه
web = Flask(__name__)
@web.route('/')
def home():
    return "Bot is running!"

def run_web():
    port = int(os.environ.get("PORT", 10000))
    web.run(host="0.0.0.0", port=port)

threading.Thread(target=run_web, daemon=True).start()

async def start(update, context):
    if update.effective_user.id != ALLOWED_USER_ID:
        await update.message.reply_text("⛔ شما دسترسی به این ربات ندارید.")
        return
    await update.message.reply_text("سلام! من روشنم 🤖")

async def chat(update, context):
    if update.effective_user.id != ALLOWED_USER_ID:
        await update.message.reply_text("⛔ شما دسترسی به این ربات ندارید.")
        return
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=update.message.text
        )
        await update.message.reply_text(response.text)
    except Exception as e:
        print(e)
        await update.message.reply_text("یه لحظه صبر کن، یه مشکلی پیش اومد...")

app = Application.builder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))
print("Bot is running...")
app.run_polling()
