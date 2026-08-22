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
    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin:
        return
    try:
        import imageio_ffmpeg
        ffmpeg_source = imageio_ffmpeg.get_ffmpeg_exe()
        ffmpeg_dest = os.path.join(os.path.dirname(__file__), "ffmpeg")
        if not os.path.exists(ffmpeg_dest):
            shutil.copy2(ffmpeg_source, ffmpeg_dest)
            os.chmod(ffmpeg_dest, 0o755)
            print("FFmpeg avtomatik o'rnatildi!")
    except Exception as e:
        print(f"FFmpeg o'rnatishda xatolik: {e}")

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
