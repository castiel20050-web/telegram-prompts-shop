import os
import asyncio

from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message,
    CallbackQuery,
    LabeledPrice,
    PreCheckoutQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton
)
from aiogram.filters import CommandStart

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@stramon1s"

if not TOKEN:
    raise RuntimeError("Не задан BOT_TOKEN в Railway Variables")

bot = Bot(token=TOKEN)
dp = Dispatcher()

PROMPTS = {
    "50": {
        "name": "Базовый промпт",
        "price": 50,
        "text": (
            "Ты профессиональный помощник по работе с ИИ. "
            "Создай качественный результат по моей идее: [ВСТАВЬ ИДЕЮ]. "
            "Учитывай детали и предложи лучший вариант."
        )
    },
    "100": {
        "name": "Продвинутый промпт",
        "price": 100,
        "text": (
            "Выступи в роли эксперта в выбранной мной области. "
            "Проанализируй задачу, продумай несколько вариантов "
            "и подготовь подробный, структурированный результат. "
            "Моя задача: [ВСТАВЬ ЗАДАЧУ]."
        )
    },
    "200": {
        "name": "Профессиональный промпт",
        "price": 200,
        "text": (
            "Ты эксперт мирового уровня в своей области. "
            "Создай профессиональное решение моей задачи. "
            "Учитывай контекст, ограничения, детали и качество. "
            "В конце проверь результат и предложи улучшения. "
            "Задача: [ВСТАВЬ ЗАДАЧУ]."
        )
    },
    "500": {
        "name": "Премиум-промпт",
        "price": 500,
        "text": (
            "Работай как команда опытных специалистов. "
            "Сначала проанализируй мою задачу, затем разработай "
            "детальный план, создай максимально качественный "
            "результат и проведи его проверку. "
            "Предложи дополнительные идеи и улучшения. "
            "Моя задача: [ВСТАВЬ ЗАДАЧУ]."
        )
    }
}


def subscribe_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📢 Подписаться на канал",
            url="https://t.me/stramon1s"
        )],
        [InlineKeyboardButton(
            text="✅ Проверить подписку",
            callback_data="check"
        )]
    ])


def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="🛍 Купить за 50 ⭐",
            callback_data="buy:50"
        )],
        [InlineKeyboardButton(
            text="💎 Купить за 100 ⭐",
            callback_data="buy:100"
        )],
        [InlineKeyboardButton(
            text="🔥 Купить за 200 ⭐",
            callback_data="buy:200"
        )],
        [InlineKeyboardButton(
            text="👑 Купить за 500 ⭐",
            callback_data="buy:500"
        )],
        [InlineKeyboardButton(
            text="👤 Профиль",
            callback_data="profile"
        )]
    ])


async def subscribed(user_id):
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status in (
            "member",
            "administrator",
            "creator"
        )
    except Exception:
        return False


async def show_menu(message):
    await message.answer(
        "🏪 Магазин промптов\n\n"
        "Выбери подходящий вариант:",
        reply_markup=menu()
    )


@dp.message(CommandStart())
async def start(message: Message):
    if not await subscribed(message.from_user.id):
        await message.answer(
            "👋 Добро пожаловать в магазин!\n\n"
            "Для доступа подпишись на наш канал:",
            reply_markup=subscribe_keyboard()
        )
    else:
        await show_menu(message)


@dp.callback_query(F.data == "check")
async def check(callback: CallbackQuery):
    if await subscribed(callback.from_user.id):
        await callback.answer("Подписка подтверждена!")
        await callback.message.answer(
            "✅ Отлично! Добро пожаловать в магазин.",
            reply_markup=menu()
        )
    else:
        await callback.answer(
            "Сначала подпишись на канал!",
            show_alert=True
        )


@dp.callback_query(F.data.startswith("buy:"))
async def buy(callback: CallbackQuery):
    if not await subscribed(callback.from_user.id):
        await callback.message.answer(
            "Сначала подпишись на канал:",
            reply_markup=subscribe_keyboard()
        )
        await callback.answer()
        return

    product_id = callback.data.split(":", 1)[1]
    product = PROMPTS.get(product_id)

    if not product:
        await callback.answer("Товар не найден.", show_alert=True)
        return

    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title=product["name"],
        description="Покупка AI-промпта",
        payload=f"prompt_{product_id}",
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
async def checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)


@dp.message(F.successful_payment)
async def payment(message: Message):
    payload = message.successful_payment.invoice_payload

    if not payload.startswith("prompt_"):
        await message.answer("Не удалось определить покупку.")
        return

    product_id = payload.replace("prompt_", "", 1)
    product = PROMPTS.get(product_id)

    if product:
        await message.answer(
            "🎉 Оплата прошла успешно!\n\n"
            f"📦 {product['name']}\n\n"
            "Твой промпт:\n\n"
            f"{product['text']}\n\n"
            "Спасибо за покупку! ❤️"
        )
    else:
        await message.answer(
            "Оплата получена, но товар не найден. "
            "Обратись к администратору."
        )


@dp.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    await callback.message.answer(
        "👤 Твой профиль\n\n"
        f"ID: {callback.from_user.id}\n"
        f"Имя: {callback.from_user.first_name}"
    )
    await callback.answer()


async def main():
    print("Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
