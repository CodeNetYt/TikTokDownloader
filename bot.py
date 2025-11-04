# codenet
# Please subscribe
from telebot import TeleBot
import yt_dlp
import tempfile
import os
TOKEN = '8317940578:AAGchMKa--XYJVlWAb8LjkHoqxfkxa_j8gw'
bot = TeleBot(TOKEN)

def cleanup(temp_dir):
    try:
        if temp_dir and os.path.isdir(temp_dir):
            for f in os.listdir(temp_dir):
                os.remove(os.path.join(temp_dir, f))
            os.rmdir(temp_dir)
    except:
        pass

def download_video(url):
    temp_dir = tempfile.mkdtemp(prefix='TikTok_')
    media_item = []
    ydl_opts = {
        'quiet': True,
        'format': 'mp4/best',
        'outtmpl': os.path.join(temp_dir, '%(id)s.%(ext)s%'),
        'merge_output_format': 'mp4',
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            entries = info.get('entries', [info])
            for entry in entries:
                file_path = ydl.prepare_filename(entry)
                if os.path.exists(file_path):
                    media_item.append({
                        'type':'video',
                        'path': file_path,
                        'title': entry.get('title') or '---'
                    })
        return {'temp_dir': temp_dir, 'items': media_item}
    except Exception as e:
        return {'error': f'Erorr Downloading video: {e}'}
@bot.message_handler(commands=['start'])
def start(message):
    first_name = message.from_user.first_name or 'Friend'
    bot.send_message(message.chat.id, f'Hello {first_name}!\n Send a TikTok video Link to Download🎬')
@bot.message_handler(func=lambda message: True)
def handel(message):
    url = message.text.strip()
    if not url.startswith('http'):
        bot.send_message(message.chat.id, f'⚠️ Please send a valid TikTok link.')
        return
    loading = bot.send_message(message.chat.id, 'Downloading media... 📥')
    result = download_video(url)
    if 'error' in result:
        bot.edit_message_text(result['error'], message.chat.id, loading.message_id)
        return
    temp_dir = result['temp_dir']
    items = result['items']
    if not items:
        bot.edit_message_text('❌ No media found', message.chat.id, loading.message_id)
        cleanup(temp_dir)
        return
    try:
        open_file = []
        for item in items:
            path = item['path']
            title = item['title']
            fobj = open(path, 'rb')
            open_file.append(fobj)
            caption = f'{title}'
            bot.send_video(message.chat.id, fobj, caption=caption, parse_mode='HTML')
        bot.delete_message(message.chat.id, loading.message_id)
        for f in open_file:
            f.close()
        cleanup(temp_dir)
    except Exception as e:
        bot.edit_message_text(f"❌ Error sending media: \n{e}", message.chat.id, loading.message_id)
bot.infinity_polling()