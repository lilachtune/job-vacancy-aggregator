import structlog
from tortoise import Tortoise

log = structlog.get_logger(__name__)

TORTOISE_ORM = {
    "connections": {
        "default": {
            "engine": "tortoise.backends.sqlite",
            "credentials": {"file_path": "parser_lab.sqlite"},
        }
    },
    "apps": {
        "models": {
            "models": [
                "aerich.models",
                "src.models.jobs",
                "src.models.vacancies",
                "src.models.attributes",
            ],
            "default_connection": "default",
        }
    },
}


async def init_db():
    """Инициализация базы данных"""
    await Tortoise.init(config=TORTOISE_ORM)
    await Tortoise.generate_schemas()


async def close_db():
    """Закрытие соединения с БД"""
    await Tortoise.close_connections()
