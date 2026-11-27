import os
import asyncio
import sqlite3

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message, CallbackQuery, LabeledPrice,
    PreCheckoutQuery, InlineKeyboardMarkup,
    InlineKeyboardButton
)

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@stramon1s"
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
DB_PATH = os.getenv("DB_PATH", "shop.db")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN is missing!")

bot = Bot(token=TOKEN)
dp = Dispatcher()

# ---------------- PRODUCTS ----------------

CATEGORIES = {
    "images": "🎨 Изображения",
    "chatgpt": "🤖 ChatGPT",
    "texts": "✍️ Тексты",
    "business": "💼 Бизнес"
}

PRODUCTS = {
    "p1": {
        "category": "images",
        "name": "AI-фотограф",
        "price": 50,
        "description": "Промпт для создания красивых изображений.",
        "prompt": "Ты профессиональный AI-фотограф. Создай детальное описание изображения по моей идее. Учитывай освещение, композицию, стиль и атмосферу. Моя идея: [ВСТАВЬ ИДЕЮ]."
    },
    "p2": {
        "category": "images",
        "name": "Кинематографичный стиль",
        "price": 100,
        "description": "Промпт для кинематографичных изображений.",
        "prompt": "Ты эксперт по визуальному искусству. Разработай кинематографичную сцену с подробным описанием композиции, освещения, цветовой палитры и атмосферы. Сцена: [ТВОЯ ИДЕЯ]."
    },
    "p3": {
        "category": "chatgpt",
        "name": "Умный помощник",
        "price": 50,
        "description": "Универсальный помощник для задач.",
        "prompt": "Ты мой интеллектуальный помощник. Помогай решать задачи, объясняй сложные темы простым языком и предлагай несколько вариантов решения. Моя задача: [ЗАДАЧА]."
    },
    "p4": {
        "category": "chatgpt",
        "name": "Профессиональный эксперт",
        "price": 200,
        "description": "Подробный анализ и экспертные ответы.",
        "prompt": "Выступи в роли опытного эксперта в нужной области. Проанализируй мою задачу, выяви ограничения, составь пошаговое решение и проверь его качество. Объясняй свои рекомендации. Задача: [ЗАДАЧА]."
    },
    "p5": {
        "category": "texts",
        "name": "Мастер текстов",
        "price": 100,
        "description": "Создание качественных текстов.",
        "prompt": "Ты профессиональный автор. Создай интересный, грамотный и структурированный текст с учетом аудитории, цели и нужного стиля. Тема: [ТЕМА]."
    },
    "p6": {
        "category": "texts",
        "name": "Контент-мейкер",
        "price": 200,
        "description": "Идеи для публикаций и контента.",
        "prompt": "Ты эксперт по созданию цифрового контента. Предложи оригинальные идеи публикаций, сильные заголовки и структуру материалов. Платформа: [ПЛАТФОРМА]. Тема: [ТЕМА]."
    },
    "p7": {
        "category": "business",
        "name": "Бизнес-аналитик",
        "price": 200,
        "description": "Анализ проектов и идей.",
        "prompt": "Ты бизнес-аналитик. Проанализируй представленную идею, целевую аудиторию, возможные расходы, риски и перспективы. Не обещай гарантированную прибыль. Идея: [ИДЕЯ]."
    },
    "p8": {
        "category": "business",
        "name": "Премиум-стратег",
        "price": 500,
        "description": "Комплексная стратегия проекта.",
        "prompt": "Ты команда специалистов по стратегии, маркетингу и аналитике. Разработай подробный план проекта: цели, аудитория, этапы, ресурсы, риски и способы оценки результата. Проект: [ПРОЕКТ]."
    }
}

# ---------------- DATABASE ----------------

def init_db():
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id TEXT NOT NULL,
                price INTEGER NOT NULL,
                charge_id TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_purchase(user_id, product_id, price, charge_id):
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""
            INSERT OR IGNORE INTO purchases
            (user_id, product_id, price, charge_id)
            VALUES (?, ?, ?, ?)
        """, (user_id, product_id, price, charge_id))

def get_user_purchases(user_id):
    with sqlite3.connect(DB_PATH) as db:
        return db.execute("""
            SELECT product_id, price, created_at
            FROM purchases
            WHERE user_id = ?
            ORDER BY id DESC
            LIMIT 10
        """, (user_id,)).fetchall()

def get_stats():
    with sqlite3.connect(DB_PATH) as db:
        return db.execute("""
            SELECT COUNT(*), COALESCE(SUM(price), 0)
            FROM purchases
        """).fetchone()

# ---------------- KEYBOARDS ----------------

def main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🛍 Открыть каталог",
            callback_data="catalog"
        )],
        [InlineKeyboardButton(
            text="👤 Мой профиль",
            callback_data="profile"
        )],
        [InlineKeyboardButton(
            text="ℹ️ Помощь",
            callback_data="help"
        )]
    ])

def category_keyboard():
    buttons = []

    for key, name in CATEGORIES.items():
        buttons.append([
            InlineKeyboardButton(
                text=name,
                callback_data=f"cat:{key}"
            )
        ])

    buttons.append([
        InlineKeyboardButton(
            text="🏠 Главное меню",
            callback_data="home"
        )
    ])

    return InlineKeyboardMarkup(inline_keyboard=buttons)

def product_keyboard(product_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="⭐ Купить",
            callback_data=f"buy:{product_id}"
        )],
        [InlineKeyboardButton(
            text="⬅️ Назад к категориям",
            callback_data="catalog"
        )]
    ])

def subscription_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📢 Подписаться",
            url="https://t.me/stramon1s"
        )],
        [InlineKeyboardButton(
            text="✅ Проверить подписку",
            callback_data="check"
        )]
    ])

# ---------------- SUBSCRIPTION ----------------

async def is_subscribed(user_id):
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status in (
            "member", "administrator", "creator"
        )
    except Exception as error:
        print("Subscription check error:", error)
        return False

async def require_subscription(callback):
    if await is_subscribed(callback.from_user.id):
        return True

    await callback.message.answer(
        "🔒 Для доступа к магазину подпишись на наш канал:",
        reply_markup=subscription_keyboard()
    )
    await callback.answer()
    return False

# ---------------- MENU ----------------

@dp.message(CommandStart())
async def start(message: Message):
    if not await is_subscribed(message.from_user.id):
        await message.answer(
            "👋 Добро пожаловать в PROMPT STORE!\n\n"
            "Подпишись на наш канал, чтобы открыть магазин.",
            reply_markup=subscription_keyboard()
        )
        return

    await message.answer(
        "✨ PROMPT STORE\n\n"
        "Добро пожаловать в магазин AI-промптов!\n"
        "Выбирай категорию и находи нужные инструменты.",
        reply_markup=main_keyboard()
    )

@dp.callback_query(F.data == "check")
async def check_subscription(callback: CallbackQuery):
    if await is_subscribed(callback.from_user.id):
        await callback.answer("Подписка подтверждена!")
        await callback.message.answer(
            "🎉 Доступ открыт!",
            reply_markup=main_keyboard()
        )
    else:
        await callback.answer(
            "Сначала подпишись на канал.",
            show_alert=True
        )

@dp.callback_query(F.data == "home")
async def home(callback: CallbackQuery):
    if not await require_subscription(callback):
        return

    await callback.message.answer(
        "🏠 Главное меню",
        reply_markup=main_keyboard()
    )
    await callback.answer()

# ---------------- CATALOG ----------------

@dp.callback_query(F.data == "catalog")
async def catalog(callback: CallbackQuery):
    if not await require_subscription(callback):
        return

    await callback.message.answer(
        "🛍 КАТАЛОГ\n\nВыбери категорию:",
        reply_markup=category_keyboard()
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("cat:"))
async def show_category(callback: CallbackQuery):
    if not await require_subscription(callback):
        return

    category = callback.data.split(":", 1)[1]

    if category not in CATEGORIES:
        await callback.answer("Категория не найдена.")
        return

    buttons = []

    for product_id, product in PRODUCTS.items():
        if product["category"] == category:
            buttons.append([
                InlineKeyboardButton(
                    text=f"{product['name']} — {product['price']} ⭐",
                    callback_data=f"product:{product_id}"
                )
            ])

    buttons.append([
        InlineKeyboardButton(
            text="⬅️ Все категории",
            callback_data="catalog"
        )
    ])

    await callback.message.answer(
        f"{CATEGORIES[category]}\n\nВыбери товар:",
        reply_markup=InlineKeyboardMarkup(
            inline_keyboard=buttons
        )
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("product:"))
async def show_product(callback: CallbackQuery):
    if not await require_subscription(callback):
        return

    product_id = callback.data.split(":", 1)[1]
    product = PRODUCTS.get(product_id)

    if not product:
        await callback.answer("Товар не найден.")
        return

    await callback.message.answer(
        f"📦 {product['name']}\n\n"
        f"{product['description']}\n\n"
        f"💰 Цена: {product['price']} ⭐",
        reply_markup=product_keyboard(product_id)
    )
    await callback.answer()

# ---------------- PAYMENTS ----------------

@dp.callback_query(F.data.startswith("buy:"))
async def buy_product(callback: CallbackQuery):
    if not await require_subscription(callback):
        return

    product_id = callback.data.split(":", 1)[1]
    product = PRODUCTS.get(product_id)

    if not product:
        await callback.answer("Товар не найден.")
        return

    payload = f"prompt:{product_id}:{callback.from_user.id}"

    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title=product["name"],
        description=product["description"],
        payload=payload,
        currency="XTR",
        prices=[
            LabeledPrice(
                label=product["name"],
                amount=product["price"]
            )
        ]
    )

    await callback.answer()

@dp.pre_checkout_query()
async def pre_checkout(query: PreCheckoutQuery):
    parts = query.invoice_payload.split(":")

    if len(parts) != 3 or parts[0] != "prompt":
        await query.answer(
            ok=False,
            error_message="Некорректный заказ."
        )
        return

    product = PRODUCTS.get(parts[1])

    if not product:
        await query.answer(
            ok=False,
            error_message="Товар больше недоступен."
        )
        return

    if str(query.from_user.id) != parts[2]:
        await query.answer(
            ok=False,
            error_message="Этот счёт создан для другого пользователя."
        )
        return

    if query.currency != "XTR" or query.total_amount != product["price"]:
        await query.answer(
            ok=False,
            error_message="Не совпадает сумма заказа."
        )
        return

    await query.answer(ok=True)

@dp.message(F.successful_payment)
async def successful_payment(message: Message):
    payment = message.successful_payment
    parts = payment.invoice_payload.split(":")

    if len(parts) != 3 or parts[0] != "prompt":
        await message.answer(
            "Оплата получена. Обратись в поддержку."
        )
        return

    product_id = parts[1]
    product = PRODUCTS.get(product_id)

    if not product or parts[2] != str(message.from_user.id):
        await message.answer(
            "Оплата получена, но заказ нужно проверить. "
            "Обратись в поддержку."
        )
        return

    if (
        payment.currency != "XTR"
        or payment.total_amount != product["price"]
    ):
        await message.answer(
            "Не удалось проверить сумму заказа. "
            "Обратись в поддержку."
        )
        return

    save_purchase(
        message.from_user.id,
        product_id,
        product["price"],
        payment.telegram_payment_charge_id
    )

    await message.answer(
        "🎉 ОПЛАТА УСПЕШНА!\n\n"
        f"📦 Товар: {product['name']}\n"
        f"⭐ Оплачено: {product['price']}\n\n"
        "🎁 ТВОЙ ПРОМПТ:\n\n"
        f"{product['prompt']}\n\n"
        "Спасибо за покупку! ❤️",
        reply_markup=main_keyboard()
    )

# ---------------- PROFILE ----------------

@dp.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    if not await require_subscription(callback):
        return

    purchases = get_user_purchases(callback.from_user.id)

    text = (
        "👤 ТВОЙ ПРОФИЛЬ\n\n"
        f"Имя: {callback.from_user.first_name}\n"
        f"ID: {callback.from_user.id}\n"
        f"Покупок в истории: {len(purchases)}\n\n"
    )

    if purchases:
        text += "📦 Последние покупки:\n"

        for product_id, price, date in purchases:
            product = PRODUCTS.get(product_id)
            name = product["name"] if product else product_id
            text += f"• {name} — {price} ⭐ ({date})\n"
    else:
        text += "Пока покупок нет."

    await callback.message.answer(text)
    await callback.answer()

# ---------------- HELP ----------------

@dp.callback_query(F.data == "help")
async def help_menu(callback: CallbackQuery):
    await callback.message.answer(
        "ℹ️ ПОМОЩЬ\n\n"
        "1. Выбери категорию.\n"
        "2. Открой понравившийся промпт.\n"
        "3. Нажми Купить.\n"
        "4. Оплати Telegram Stars.\n"
        "5. Получи промпт автоматически.\n\n"
        "Канал: https://t.me/stramon1s"
    )
    await callback.answer()

# ---------------- ADMIN ----------------

@dp.message(Command("stats"))
async def admin_stats(message: Message):
    if not ADMIN_ID or message.from_user.id != ADMIN_ID:
        return

    count, total = get_stats()

    await message.answer(
        "📊 СТАТИСТИКА МАГАЗИНА\n\n"
        f"Всего покупок: {count}\n"
        f"Получено Stars: {total} ⭐"
    )

# ---------------- START ----------------

async def main():
    init_db()
    print("PROMPT STORE started!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
