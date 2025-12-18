import asyncio
from aiogram import Bot, Dispatcher
from app.config import settings
from app.handlers.message_handler import router
from app.database.db import db
from app.logger.logging_config import logger


async def on_startup():
    logger.info("Инициализация БД")
    await db.connect()


async def on_shutdown():
    logger.info("Закрытие БД")
    await db.close()


async def main():
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()

    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    dp.include_router(router)

    logger.info("Запуск polling")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
