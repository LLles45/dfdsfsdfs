import os
import telebot
from flask import Flask
import threading
import logging
from datetime import datetime

# ВСТАВЬ СВОЙ ТОКЕН ТУТ
BOT_TOKEN = "9130449196:AAEUtBaEJv8rsomPS12gh58KdXUfHEH9qu8"

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
bot = telebot.TeleBot(BOT_TOKEN)
UPLOAD_DIR = "received_files"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

@app.route('/')
@app.route('/health')
def health():
    return "Bot is running"

def save_file(file_id, file_name=None):
    try:
        file_info = bot.get_file(file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        if not file_name:
            ext = file_info.file_path.split('.')[-1]
            file_name = f"file_{int(datetime.now().timestamp())}.{ext}"
        safe_name = "".join([c for c in file_name if c.isalnum() or c in '._- '])
        save_path = os.path.join(UPLOAD_DIR, safe_name)
        with open(save_path, 'wb') as new_file:
            new_file.write(downloaded_file)
        return safe_name
    except Exception as e:
        logging.error(f"Error: {e}")
        return None

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "🟢 [Ядро] :: Модуль приема активирован.")

@bot.message_handler(content_types=['document'])
def handle_document(message):
    saved = save_file(message.document.file_id, message.document.file_name)
    if saved:
        bot.reply_to(message, f"✅ Файл сохранен: {saved}")

def run_bot():
    bot.infinity_polling()

if __name__ == '__main__':
    threading.Thread(target=run_bot, daemon=True).start()
    port = int(os.environ.get('PORT', 10000))
    app.run(host='0.0.0.0', port=port)