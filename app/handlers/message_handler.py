from aiogram import Router
from aiogram.types import Message

from app.database.db import db
from app.llm.llm import ask_llm
from app.llm.sql_builder import build_sql
from app.logger.logging_config import logger
from app.schemas.nlp_schema import QuerySchema

router = Router()


@router.message()
async def handle_message(message: Message):
    result: int = 0
    logger.info("Получено сообщение: %s", message.text)

    try:
        llm_dict = await ask_llm(message.text)
        query = QuerySchema.model_validate(llm_dict)

        sql = build_sql(query)
        value = await db.fetchval(sql)

        if value is not None:
            result = int(value)

        logger.info("Ответ пользователю: %d", result)

    except Exception:
        logger.exception("Ошибка при обработке сообщения: %s", message.text)
        result = 0

    await message.answer(str(result))
