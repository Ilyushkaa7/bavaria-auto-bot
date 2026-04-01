import asyncio
import os
import logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher

from app.handlers import register_handlers

logging.basicConfig(level=logging.INFO)

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise ValueError("Не найден BOT_TOKEN в файле .env")

bot = Bot(token=TOKEN)
dp = Dispatcher()

register_handlers(dp)

async def main():
    bot_info = await bot.get_me()
    print("Bavaria Motors запущен!")
    print(f"🤖 @{bot_info.username}")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())