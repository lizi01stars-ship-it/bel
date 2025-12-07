#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Echo Bot для Telegram
=====================

Простой бот-повторитель, демонстрирующий базовые возможности библиотеки python-telegram-bot.

Инструкция по запуску:
1. Установите Python 3.12 или новее
2. Установите необходимую библиотеку: pip install python-telegram-bot>=20.0
3. Создайте бота через @BotFather в Telegram и получите токен
4. Задайте переменную окружения с токеном:
   - Linux/macOS: export BOT_TOKEN="ваш_токен"
   - Windows (cmd): set BOT_TOKEN="ваш_токен"
   - Windows (PowerShell): $env:BOT_TOKEN="ваш_токен"
5. Запустите бота: python echo_bot.py

Команды бота:
- /start - приветственное сообщение
- /help - список возможностей бота
- Любой текст - бот повторит ваш текст
"""

import os
import logging
from typing import Final

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# Настройка логирования для отслеживания работы бота
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Загрузка токена бота из переменной окружения
BOT_TOKEN: Final = os.environ.get("BOT_TOKEN") or "8ПпПППППп040467727:AAF2gQ4_WCn83TbYF1CNPOg8U279uYK2q8o"
if not BOT_TOKEN:
    raise ValueError(
        "Не задан токен бота! Установите переменную окружения BOT_TOKEN. "
        "Инструкция в документации в начале файла."
    )


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик команды /start.
    Отправляет приветственное сообщение пользователю.
    """
    try:
        user = update.effective_user
        welcome_message = (
            f"Привет, {user.first_name}! 👋\n"
            "Я простой бот-эхо.\n\n"
            "Просто отправь мне любое текстовое сообщение, и я его повторю!\n"
            "Используй /help, чтобы узнать о моих возможностях."
        )
        await update.message.reply_text(welcome_message)
        logger.info(f"Пользователь {user.id} запустил бота")
    except Exception as e:
        logger.error(f"Ошибка в start_command: {e}")
        await error_handler(update, context)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик команды /help.
    Отправляет пользователю список доступных команд и возможностей.
    """
    try:
        help_text = (
            "🤖 *Справка по боту-эхо*\n\n"
            "*Доступные команды:*\n"
            "• /start - Начало работы с ботом\n"
            "• /help - Эта справка\n\n"
            "*Возможности:*\n"
            "• Отправь мне любой текст, и я его повторю\n"
            "• Я обрабатываю только текстовые сообщения\n"
            "• Работаю асинхронно для быстрого ответа\n\n"
            "Просто напиши что-нибудь, и я это повторю! 🔄"
        )
        await update.message.reply_text(help_text, parse_mode="Markdown")
        logger.info(f"Пользователь {update.effective_user.id} запросил помощь")
    except Exception as e:
        logger.error(f"Ошибка в help_command: {e}")
        await error_handler(update, context)


async def echo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Обработчик текстовых сообщений.
    Повторяет (эхо) текст, отправленный пользователем.
    """
    try:
        user_message = update.message.text
        user = update.effective_user

        # Проверяем, есть ли текст в сообщении
        if not user_message or user_message.strip() == "":
            await update.message.reply_text("Вы отправили пустое сообщение!")
            return

        # Отправляем эхо-ответ
        echo_response = f"Вы сказали: {user_message}"
        await update.message.reply_text(echo_response)

        logger.info(f"Пользователь {user.id} отправил сообщение: {user_message[:50]}...")

    except Exception as e:
        logger.error(f"Ошибка в echo_handler: {e}")
        await error_handler(update, context)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Глобальный обработчик ошибок.
    Логирует ошибки и уведомляет пользователя о проблеме.
    """
    try:
        # Логируем ошибку
        logger.error(f"Ошибка при обработке запроса: {context.error}")

        # Отправляем сообщение пользователю, если есть контекст
        if update and update.effective_message:
            error_message = (
                "Произошла ошибка при обработке вашего запроса. "
                "Попробуйте еще раз или обратитесь к разработчику."
            )
            await update.effective_message.reply_text(error_message)
    except Exception as e:
        logger.error(f"Ошибка в самом обработчике ошибок: {e}")


def main() -> None:
    """
    Основная функция инициализации и запуска бота.
    """
    try:
        # Создаем Application и передаем токен бота
        application = Application.builder().token(BOT_TOKEN).build()

        # Регистрируем обработчики команд
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))

        # Регистрируем обработчик текстовых сообщений (эхо)
        # Используем фильтр TEXT, чтобы реагировать только на текстовые сообщения
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_handler))

        # Регистрируем глобальный обработчик ошибок
        application.add_error_handler(error_handler)

        # Запускаем бота
        logger.info("Бот запускается...")
        print("✅ Бот запущен! Нажмите Ctrl+C для остановки.")

        # Запускаем поллинг обновлений
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True  # Игнорируем накопившиеся обновления
        )

    except ValueError as e:
        logger.error(f"Ошибка конфигурации: {e}")
        print(f"❌ Ошибка: {e}")
        print("Проверьте, правильно ли задан BOT_TOKEN")
    except Exception as e:
        logger.error(f"Критическая ошибка при запуске бота: {e}")
        print(f"❌ Критическая ошибка: {e}")


if __name__ == "__main__":
    main()