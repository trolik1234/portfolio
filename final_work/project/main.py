import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.exceptions import TelegramAPIError
from dotenv import load_dotenv
from rate_limit import RateLimitMiddleware

import routes

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

logging.basicConfig(level=logging.INFO)


async def main() -> None:
    bot = Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    commands = [
        BotCommand(command="start", description="Запуск бота та вибір курсу"),
        BotCommand(command="messages", description="Переглянути питання користувачів(ТІЛЬКИ АДМІНИ)"),
        BotCommand(command="answer", description="Відповісти на питання, [/answer ID](ТІЛЬКИ АДМІНИ)"),
    ]

    dp = Dispatcher(storage=MemoryStorage())

    dp.message.middleware(RateLimitMiddleware())

    dp.include_router(routes.router)

    await bot.set_my_commands(commands)

    try:
        await dp.start_polling(bot)
    except TelegramAPIError as e:
        logging.error(f"Ошибка при запуске TelegramAPIError: {e}")
    finally:
        await bot.session.close()



if __name__ == '__main__':
    asyncio.run(main())