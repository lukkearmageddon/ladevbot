import asyncio
import logging
from logging.handlers import RotatingFileHandler

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand, BotCommandScopeChat
from aiogram.fsm.storage.memory import MemoryStorage

from .config import config
from .db import close_db, init_db
from .handlers_admin import admin_router
from .handlers_user import user_router
from .utils import ADMIN_USER_ID

# Logging configuration
log_handlers = [
    RotatingFileHandler(
        "data/bot.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    ),
    logging.StreamHandler(),
]

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=log_handlers,
)
logger = logging.getLogger(__name__)

bot = Bot(token=config.BOT_TOKEN.get_secret_value()) if config.BOT_TOKEN else None


dp = Dispatcher(storage=MemoryStorage())


def include_routers() -> None:
    dp.include_router(user_router)
    dp.include_router(admin_router)


async def on_startup() -> None:
    await init_db()
    logger.info("Bot started")


async def on_shutdown() -> None:
    await close_db()
    if bot is not None and hasattr(bot, "session"):
        await bot.session.close()
    logger.info("Bot stopped")


async def run_bot() -> None:
    if not config.BOT_TOKEN:
        logger.error("BOT_TOKEN environment variable is not set")
        return

    assert bot is not None, "Bot is not initialized; BOT_TOKEN missing"
    include_routers()

    await on_startup()
    try:
        if ADMIN_USER_ID:
            await bot.set_my_commands([
                BotCommand(command="mainadminmenu", description="Open admin panel (admin only)"),
                BotCommand(command="start", description="Start the bot and shot main menu")
            ],
                scope=BotCommandScopeChat(chat_id=ADMIN_USER_ID),
            )
        await bot.set_my_commands([BotCommand(command="start", description="Start the bot and show main menu")])
        await dp.start_polling(bot)
    except Exception as exc:
        logger.error("Error during bot execution: %s", exc)
    finally:
        await on_shutdown()


def main() -> None:
    try:
        asyncio.run(run_bot())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Exited by user")
    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
