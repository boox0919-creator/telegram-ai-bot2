import os
import requests
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters

# ====== ENV VARIABLES ======
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# ====== SIMPLE CACHE ======
cache = {}

# ====== GEMINI FUNCTION ======
def get_gemini_response(user_text):
    if user_text in cache:
        return cache[user_text]

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"

    headers = {
        "Content-Type": "application/json"
    }

    data = {
        "contents": [
            {
                "parts": [
                    {"text": user_text}
                ]
            }
        ]
    }

    try:
        response = requests.post(url, headers=headers, json=data, timeout=10)

        if response.status_code != 200:
            return "❌ حدث خطأ في الاتصال بـ Gemini API"

        result = response.json()

        text = result["candidates"][0]["content"]["parts"][0]["text"]

        # cache result
        cache[user_text] = text

        return text

    except Exception:
        return "⚠️ حصل خطأ غير متوقع، حاول مرة أخرى"

# ====== COMMAND HANDLERS ======
def start(update, context):
    update.message.reply_text("🚀 البوت شغال! أرسل أي رسالة وسأرد عليك.")

# ====== MESSAGE HANDLER ======
def handle_message(update, context):
    user_text = update.message.text

    # instant feedback
    msg = update.message.reply_text("⏳ جاري الرد...")

    reply = get_gemini_response(user_text)

    # edit previous message instead of sending new
    msg.edit_text(reply)

# ====== MAIN ======
def main():
    if not TELEGRAM_TOKEN or not GEMINI_API_KEY:
        print("❌ تأكد من إعداد المتغيرات البيئية")
        return

    updater = Updater(TELEGRAM_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_message))

    print("✅ Bot Started...")
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
