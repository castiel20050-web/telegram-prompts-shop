
import os
import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message, CallbackQuery, LabeledPrice,
    PreCheckoutQuery, InlineKeyboardMarkup,
    InlineKeyboardButton
)
from aiogram.filters import CommandStart

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@stramon1s"

bot = Bot(TOKEN)
dp = Dispatcher()

PROMPTS = {
    "1": {
        "name": "Промпт для создания изображений",
        "text": "Ты профессиональный AI-дизайнер. Создай качественное, детализированное изображение по следующему описанию: [ТВОЯ ИДЕЯ]."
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
        [InlineKeyboardButton(text="🛍 Купить промпт — 100 ⭐", callback_data="buy")],
        [InlineKeyboardButton(text="👤 Профиль", callback_data="profile")]
    ])

async def subscribed(user_id):
    try:
        member = await bot.get_chat_member(CHANNEL, user_id)
        return member.status in ("member", "administrator", "creator")
    except Exception:
        return False

@dp.message(CommandStart())
async def start(message: Message):
    if not await subscribed(message.from_user.id):
        await message.answer(
            "👋 Добро пожаловать!\n\nДля доступа к магазину подпишись на канал:",
            reply_markup=subscribe_keyboard()
        )
    else:
        await message.answer("🏪 Магазин промптов\n\nВыбери действие:", reply_markup=menu())

@dp.callback_query(F.data == "check")
async def check(callback: CallbackQuery):
    if await subscribed(callback.from_user.id):
        await callback.message.answer("✅ Подписка подтверждена!", reply_markup=menu())
    else:
        await callback.answer("Сначала подпишись на канал!", show_alert=True)

@dp.callback_query(F.data == "buy")
async def buy(callback: CallbackQuery):
    if not await subscribed(callback.from_user.id):
        await callback.message.answer("Сначала подпишись на канал!", reply_markup=subscribe_keyboard())
        return

    await bot.send_invoice(
        chat_id=callback.from_user.id,
        title="AI-промпт",
        description="Покупка одного промпта",
        payload="prompt_1",
        currency="XTR",
        prices=[LabeledPrice(label="Промпт", amount=100)]
    )
    await callback.answer()

@dp.pre_checkout_query()
async def checkout(query: PreCheckoutQuery):
    await query.answer(ok=True)

@dp.message(F.successful_payment)
async def payment(message: Message):
    if message.successful_payment.invoice_payload == "prompt_1":
        await message.answer(
            "🎉 Спасибо за покупку!\n\n"
            + PROMPTS["1"]["text"]
        )

@dp.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery):
    await callback.message.answer(
        f"👤 Твой профиль\nID: {callback.from_user.id}"
    )
    await callback.answer()

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
