import asyncio
import logging
import os
import shutil
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from config import BOT_TOKEN
from database import init_db
from handlers import start, chat, quiz, vocabulary, grammar, admin

logging.basicConfig(level=logging.INFO)

def setup_ffmpeg():
    """FFmpeg ni avtomatik o'rnatish"""
    ffmpeg_dest = os.path.join(os.path.dirname(__file__), "venv", "Scripts", "ffmpeg.exe")
    
    # Agar ffmpeg allaqachon bo'lsa, hech narsa qilmaymiz
    if os.path.exists(ffmpeg_dest):
        return
    
    # imageio_ffmpeg dan ffmpeg ni topishga harakat qilamiz
    try:
        import imageio_ffmpeg
        ffmpeg_source = imageio_ffmpeg.get_ffmpeg_exe()
        if os.path.exists(ffmpeg_source):
            shutil.copy2(ffmpeg_source, ffmpeg_dest)
            print("✅ FFmpeg avtomatik o'rnatildi!")
        else:
            print("⚠️ FFmpeg topilmadi. Manual o'rnatish kerak.")
    except ImportError:
        print("⚠️ imageio_ffmpeg o'rnatilmagan. pip install imageio-ffmpeg")

async def main():
    setup_ffmpeg()
    await init_db()

    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    dp.include_router(start.router)
    dp.include_router(chat.router)
    dp.include_router(quiz.router)
    dp.include_router(vocabulary.router)
    dp.include_router(grammar.router)
    dp.include_router(admin.router)

    print("Bot ishga tushdi!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
