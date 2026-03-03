"""
Telegram Casting Bot
Установка: pip install python-telegram-bot==21.6 gspread google-auth
Запуск: python casting_bot.py
"""

import logging
from datetime import datetime
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, ConversationHandler
)
import gspread
from google.oauth2.service_account import Credentials

# ───────────────────────── НАСТРОЙКИ ─────────────────────────
BOT_TOKEN = "8770926600:AAE_mfsq73QVaqcbsfbRqSE_GSJHLDtLtak"
SPREADSHEET_ID = "1Iqui2veLxJiJ7q_eX02V26ChU_qZENFXKw8U7KbUv5Y"
SHEET_NAME = "Ответы на форму (1)"
SERVICE_ACCOUNT_FILE = "service_account.json"
ADMIN_ID = 822207417
CHANNEL_ID = -1003549875351  # Приватный канал для видео
# ─────────────────────────────────────────────────────────────

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

NAME, CITY, PHONE, SOCIAL, PC, VIDEO = range(6)

PC_KEYBOARD = ReplyKeyboardMarkup(
    [["✅ Да", "❌ Нет"]],
    one_time_keyboard=True,
    resize_keyboard=True
)


def get_sheet():
    scopes = [
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive"
    ]
    creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=scopes)
    client = gspread.authorize(creds)
    return client.open_by_key(SPREADSHEET_ID).worksheet(SHEET_NAME)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text(
        "Привет! 👋✨\n\n"
        "Ты попала на кастинг — заполни короткую анкету и мы с тобой свяжемся! 🔥\n\n"
        "Всего 6 вопросов, это займёт 2 минуты ⚡\n\n"
        "Поехали! 🚀\n\n"
        "*Шаг 1/6* — Как тебя зовут?\n"
        "Напиши своё *Имя и Фамилию* 👇",
        parse_mode="Markdown"
    )
    return NAME


async def handle_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["name"] = update.message.text.strip()
    first_name = context.user_data["name"].split()[0]
    await update.message.reply_text(
        f"Отлично, {first_name}! 💫\n\n"
        "*Шаг 2/6* — В каком городе ты живёшь? 🌍",
        parse_mode="Markdown"
    )
    return CITY


async def handle_city(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["city"] = update.message.text.strip()
    await update.message.reply_text(
        "Круто! 🙌\n\n"
        "*Шаг 3/6* — Напиши свой номер телефона или Telegram/WhatsApp 📱\n"
        "_(чтобы мы могли с тобой связаться)_",
        parse_mode="Markdown"
    )
    return PHONE


async def handle_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["phone"] = update.message.text.strip()
    await update.message.reply_text(
        "Записала! ✍️\n\n"
        "*Шаг 4/6* — Пришли ссылку на свои соц. сети 🔗\n"
        "_(Instagram, TikTok, VK — что есть)_",
        parse_mode="Markdown"
    )
    return SOCIAL


async def handle_social(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["social"] = update.message.text.strip()
    await update.message.reply_text(
        "Супер! 🔥\n\n"
        "*Шаг 5/6* — Есть ли у тебя компьютер? 💻",
        parse_mode="Markdown",
        reply_markup=PC_KEYBOARD
    )
    return PC


async def handle_pc(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["pc"] = update.message.text.strip()
    await update.message.reply_text(
        "Почти готово! Остался последний шаг 🎉\n\n"
        "*Шаг 6/6* — Отправь видео о себе 🎥\n\n"
        "Расскажи коротко:\n"
        "• Кто ты и чем занимаешься сейчас?\n"
        "• Какие у тебя навыки?\n\n"
        "_Можно отправить кружочек или обычное видео_ 👇",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove()
    )
    return VIDEO


async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    msg = update.message
    name = context.user_data.get("name", "")
    city = context.user_data.get("city", "")
    phone = context.user_data.get("phone", "")
    social = context.user_data.get("social", "")
    pc = context.user_data.get("pc", "")
    date = datetime.now().strftime("%d.%m.%Y %H:%M")

    caption = (
        f"🎬 *Новая анкета!*\n\n"
        f"👤 *Имя:* {name}\n"
        f"🌍 *Город:* {city}\n"
        f"📱 *Телефон:* {phone}\n"
        f"🔗 *Соц. сети:* {social}\n"
        f"💻 *Компьютер:* {pc}\n"
        f"📅 *Дата:* {date}"
    )

    video_link = "нет ссылки"

    # Пересылаем видео в канал и получаем ссылку
    try:
        forwarded = await msg.forward(chat_id=CHANNEL_ID)
        # Получаем ID канала без -100 для ссылки
        channel_id_str = str(CHANNEL_ID).replace("-100", "")
        video_link = f"https://t.me/c/{channel_id_str}/{forwarded.message_id}"
        logger.info(f"✅ Видео переслано в канал: {video_link}")

        # Отправляем карточку в канал
        await msg.get_bot().send_message(
            chat_id=CHANNEL_ID,
            text=caption,
            parse_mode="Markdown"
        )

        # Уведомляем админа
        await msg.get_bot().send_message(
            chat_id=ADMIN_ID,
            text=f"✅ Новая анкета от {name}!\n🎥 Видео: {video_link}",
            parse_mode="Markdown"
        )
    except Exception as e:
        logger.error(f"❌ Ошибка пересылки в канал: {e}")
        # Если канал не работает — пересылаем админу
        try:
            await msg.forward(chat_id=ADMIN_ID)
            await msg.get_bot().send_message(
                chat_id=ADMIN_ID,
                text=caption,
                parse_mode="Markdown"
            )
            video_link = "переслано в личку"
        except Exception as e2:
            logger.error(f"❌ Ошибка пересылки админу: {e2}")

    # Сохраняем в таблицу
    try:
        sheet = get_sheet()
        # Проверяем заголовки
        headers = sheet.row_values(1)
        if not headers:
            sheet.append_row([
                "Дата", "Имя и Фамилия", "Город", "Телефон/Telegram",
                "Соц. сети", "Компьютер", "Видео (ссылка)"
            ])
        row = [date, name, city, phone, social, pc, video_link]
        sheet.append_row(row)
        logger.info(f"✅ Записано в таблицу: {row}")
        saved = True
    except Exception as e:
        logger.error(f"❌ Ошибка записи в таблицу: {e}")
        saved = False

    if saved:
        await msg.reply_text(
            "🎉 *Анкета принята!*\n\n"
            "Ты огонь, спасибо что заполнила! 🔥\n"
            "Мы просмотрим всё и свяжемся с тобой в ближайшее время 💌\n\n"
            "Удачи! ✨",
            parse_mode="Markdown"
        )
    else:
        await msg.reply_text(
            "🎉 *Анкета принята!*\n\n"
            "Ты огонь, спасибо что заполнила! 🔥\n"
            "Мы свяжемся с тобой в ближайшее время 💌\n\n"
            "Удачи! ✨",
            parse_mode="Markdown"
        )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Анкета отменена 😔\n"
        "Если передумаешь — напиши /start и начнём заново! 💪",
        reply_markup=ReplyKeyboardRemove()
    )
    context.user_data.clear()
    return ConversationHandler.END


async def wrong_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Пожалуйста, отправь видео 🎥\n\n"
        "Можно кружочек или обычное видео из галереи!",
        parse_mode="Markdown"
    )


def main():
    app = Application.builder().token(BOT_TOKEN).build()

    video_filter = filters.VIDEO_NOTE | filters.VIDEO

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME:   [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_name)],
            CITY:   [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_city)],
            PHONE:  [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_phone)],
            SOCIAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_social)],
            PC:     [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_pc)],
            VIDEO:  [
                MessageHandler(video_filter, handle_video),
                MessageHandler(filters.ALL & ~filters.COMMAND, wrong_video)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )

    app.add_handler(conv_handler)
    logger.info("Бот запущен! ✅")
    app.run_polling()


if __name__ == "__main__":
    main()
