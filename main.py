print("🤖 Начинаю запуск бота...")

# Устанавливаем библиотеку если нет
try:
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import Application, CommandHandler, CallbackQueryHandler

    print("✅ Библиотеки загружены")
except ImportError:
    print("❌ Библиотека не установлена. Устанавливаю...")
    import subprocess
    import sys

    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-telegram-bot"])
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import Application, CommandHandler, CallbackQueryHandler

    print("✅ Библиотека установлена")

# Простой тест
questions = [
    ("Как читаешь книги?", ["От начала до конца", "Смотрю конец сначала", "Выборочно"]),
    ("Чем должна зацепить книга?", ["Сюжетом", "Любовной линией", "Философией"]),
    ("Если книга не нравится?", ["Бросаю", "Пробую позже", "Заставляю себя"]),
    ("Делаешь пометки?", ["Да, много стикеров", "Никогда", "Иногда"]),
    ("Настроение влияет?", ["Да", "Нет", "Не знаю"]),
    ("Как выбираешь книги?", ["По обложке", "По автору", "По советам"])
]

scores = [10, 20, 30]  # Баллы за варианты А, Б, В

# Результаты
quotes = {
    (60, 90): "«Чтение хороших книг открывает затаенные мысли.» Шарль Пьермон",
    (91, 120): "«Всё в человеке переходит в книгу.» Антон Чехов",
    (121, 180): "«Не запоминай то, что есть в книге!» Альберт Эйнштейн"
}


async def start(update: Update, context):
    """Начало"""
    user = update.effective_user
    context.user_data['score'] = 0
    context.user_data['q'] = 0

    await update.message.reply_text(
        f"Привет {user.first_name}! 📚\nТест о чтении книг.\n\nНажми кнопку:",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("▶️ НАЧАТЬ", callback_data="next")]
        ])
    )


async def ask(update: Update, context):
    """Задаем вопрос"""
    query = update.callback_query
    await query.answer()

    q_num = context.user_data['q']

    if q_num >= len(questions):
        await show_result(update, context)
        return

    question, options = questions[q_num]

    # Создаем кнопки
    buttons = []
    for i, option in enumerate(options):
        buttons.append([InlineKeyboardButton(
            f"{chr(65 + i)}) {option} ({scores[i]} баллов)",
            callback_data=str(scores[i])
        )])

    await query.edit_message_text(
        f"📖 Вопрос {q_num + 1}/{len(questions)}\n\n{question}",
        reply_markup=InlineKeyboardMarkup(buttons)
    )


async def answer(update: Update, context):
    """Ответ"""
    query = update.callback_query
    await query.answer()

    # Добавляем баллы
    points = int(query.data)
    context.user_data['score'] += points
    context.user_data['q'] += 1

    # Следующий вопрос
    await ask(update, context)


async def show_result(update: Update, context):
    """Результат"""
    score = context.user_data['score']

    # Находим цитату
    quote = "Спасибо за тест!"
    for (min_s, max_s), q in quotes.items():
        if min_s <= score <= max_s:
            quote = q
            break

    result_text = f"""
🎉 Готово!

🏆 Баллов: {score}

💬 Твоя цитата:
{quote}

"""

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔄 Еще раз", callback_data="restart")],
        [InlineKeyboardButton("✖️ Выход", callback_data="exit")]
    ])

    await update.callback_query.edit_message_text(result_text, reply_markup=keyboard)


async def button(update: Update, context):
    """Кнопки"""
    query = update.callback_query
    data = query.data

    if data == "next":
        await ask(update, context)
    elif data == "restart":
        context.user_data['score'] = 0
        context.user_data['q'] = 0
        await ask(update, context)
    elif data == "exit":
        await query.edit_message_text("Пока! 😊\nНапиши /start для нового теста")
    elif data in ["10", "20", "30"]:
        await answer(update, context)


async def help_cmd(update: Update, context):
    """Помощь"""
    await update.message.reply_text(
        "Простой тест о чтении книг.\n\n"
        "Команды:\n"
        "/start - начать\n"
        "/help - помощь\n\n"
        "6 вопросов → баллы → цитата"
    )


def main():
    """Запуск"""
    print("\n" + "=" * 50)
    print("🤖 ПРОСТОЙ ТЕЛЕГРАМ БОТ ДЛЯ ТЕСТА")
    print("=" * 50)

    # Получаем токен
    TOKEN = "8551024779:AAFqr9Cyo6uOXhSlKJiGkk8Mup6jveo5fXA"
    if not TOKEN:
        print("❌ Нужен токен! Получи его у @BotFather")
        return

    print("🚀 Запускаю бота...")

    try:
        # Создаем бота
        app = Application.builder().token(TOKEN).build()

        # Команды
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("help", help_cmd))
        app.add_handler(CallbackQueryHandler(button))

        print("✅ Бот запущен!")
        print("📱 Найди своего бота в Telegram и напиши /start")
        print("⏹️  Остановить бота: Ctrl+C")
        print("-" * 50)

        # Запускаем
        app.run_polling()

    except Exception as e:
        print(f"❌ Ошибка: {e}")
        print("\n🔧 Проверь:")
        print("1. Токен правильный?")
        print("2. Интернет есть?")
        print("3. Попробуй перезапустить")


if __name__ == "__main__":
    main()