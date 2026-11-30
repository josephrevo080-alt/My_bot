import os
import telebot
import yt_dlp

BOT_TOKEN = os.environ.get("208904514:AAHVw6bPLxWcqOVtPKQ-sLo9lEGUCo2bnA")
bot = telebot.TeleBot(BOT_TOKEN)


@bot.message_handler(commands=["start"])
def send_welcome(message):
  bot.reply_to(
      message,
      "أهلاً بك! أرسل لي رابط الفيديو أو الأغنية وسأحاول تحميله لك.",
  )


@bot.message_handler(func=lambda m: True)
def handle_url(message):
  url = message.text.strip()
  if not url.startswith(("http://", "https://")):
    bot.reply_to(message, "من فضلك أرسل رابطاً صحيحاً يبدأ بـ http أو https.")
    return

  status_msg = bot.reply_to(message, "جاري التحميل، انتظر قليلاً...")
  file_path = None

  try:
    ydl_opts = {
        "format": "best[ext=mp4]/best",
        "outtmpl": "download_%(id)s.%(ext)s",
        "noplaylist": True,
        "quiet": True,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
      info = ydl.extract_info(url, download=True)
      file_path = ydl.prepare_filename(info)

    with open(file_path, "rb") as media:
      if file_path.endswith((".mp3", ".m4a", ".ogg", ".opus")):
        bot.send_audio(message.chat.id, media)
      else:
        bot.send_video(message.chat.id, media)

    bot.delete_message(message.chat.id, status_msg.message_id)

  except Exception as e:
    bot.edit_message_text(
        f"تعذر تحميل الرابط: {str(e)[:120]}",
        message.chat.id,
        status_msg.message_id,
    )
  finally:
    if file_path and os.path.exists(file_path):
      os.remove(file_path)


bot.infinity_polling()
