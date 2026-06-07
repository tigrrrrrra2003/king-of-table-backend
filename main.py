import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# Настройка логов
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Переменные окружения (задай их в хостинге или в .env)
TOKEN = os.getenv("BOT_TOKEN")                  # токен бота
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")      # например: https://your.domain.com/webhook
PORT = int(os.getenv("PORT", "8443"))           # порт для webhook (на многих хостингах 8443 или 5000)


# --- Обработчики команд и сообщений ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ответ на /start."""
    await update.message.reply_text("Привет! Я бот, готов к работе 🚀")


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Повторяет любое текстовое сообщение."""
    text = update.message.text
    await update.message.reply_text(f"Ты написал: {text}")


# --- Точка входа ---

def main():
    """Создаёт и запускает бота (polling или webhook в зависимости от наличия WEBHOOK_URL)."""
    if not TOKEN:
        logger.error("❌ Не задан BOT_TOKEN. Проверь переменные окружения.")
        return

    # Создаём приложение
    app = Application.builder().token(TOKEN).build()

    # Регистрируем обработчики
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    # Выбираем режим работы
    if WEBHOOK_URL:
        # --- Режим Webhook (для сервера/хостинга типа BotHost, Heroku и т.п.) ---
        logger.info(f"Запуск в режиме webhook на {WEBHOOK_URL}:{PORT}")
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            webhook_url=f"{WEBHOOK_URL.rstrip('/')}/webhook",
            drop_pending_updates=True,
        )
    else:
        # --- Режим Polling (для локальной разработки) ---
        logger.info("Запуск в режиме polling")
        app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()