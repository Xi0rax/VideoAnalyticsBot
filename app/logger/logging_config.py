import logging

logging.basicConfig(
    level=logging.INFO,  # уровень по умолчанию
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("bot.log"),
    ],
)

logger = logging.getLogger("telegram_bot")
