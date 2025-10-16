from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery
from client import ask_gpt
from memory import clear_user_messages
from aiogram.enums import ParseMode
from user_mode import set_user_mode

router = Router()


markup = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🧹 Очистить контекст", callback_data="clear")],
    [
        InlineKeyboardButton(text="🤖 Помощник", callback_data="mode_assistant"),
        InlineKeyboardButton(text="🌐 Переводчик", callback_data="mode_translator"),
    ],
    [
        InlineKeyboardButton(text="📝 Писатель", callback_data="mode_writer"),
        InlineKeyboardButton(text="📝 Бухгалтер", callback_data="mode_accountant"),
    ]
])

markup_accountant = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="💬 Получить консультацию", callback_data="consult")],
    [InlineKeyboardButton(text="📈 Рассчитать налог с дохода", callback_data="calc_tax")],
    [InlineKeyboardButton(text="💸 Рассчитать ROI", callback_data="calc_roi")],
    [InlineKeyboardButton(text="🧮 Сложный процент", callback_data="calc_interest")],
    [InlineKeyboardButton(text="🧹 Очистить контекст", callback_data="clear")]
])


@router.message(F.text == "/start")
async def welcome(message: Message):
    await message.answer("Привет! Напишите свой вопрос!", reply_markup=markup)


@router.message(F.text == "/menu")
async def menu(message: Message):
    await message.answer("Выберите режим:", reply_markup=markup)


@router.callback_query(F.data.startswith("mode_"))
async def change_mode(callback: CallbackQuery):
    user_id = callback.from_user.id
    mode = callback.data.replace("mode_", "")
    set_user_mode(user_id, mode)

    if mode == "accountant":
        await callback.message.answer("Новый режим установлен", reply_markup=markup_accountant)
    else:
        await callback.message.answer("Новый режим установлен")
    
    await callback.answer()


@router.callback_query(F.text == "clear")
async def clear_history(callback: CallbackQuery):
    clear_user_messages(callback.from_user.id)
    await callback.message.answer("Контекст очищен!")
    await callback.answer()


@router.callback_query(F.data == "consult")
async def start_consultation(callback: CallbackQuery):
    await callback.message.answer("💬 Окей, пришли свой вопрос, и я постараюсь тебе помочь.")
    await callback.answer()


@router.callback_query(F.data == "calc_tax")
async def calc_tax(callback: CallbackQuery):
    await callback.message.answer(
        "📌 Формула расчёта налога:\n\n"
        "`Налог = Сумма * Ставка / 100`\n\n"
        "Пример: 12000 при 20% = 2400"
    )
    await callback.answer()

@router.callback_query(F.data == "calc_roi")
async def calc_roi(callback: CallbackQuery):
    await callback.message.answer(
        "📊 ROI (окупаемость инвестиций):\n\n"
        "`ROI = (Доход - Затраты) / Затраты * 100`\n\n"
        "Пример: (1500 - 1000) / 1000 * 100 = 50%"
    )
    await callback.answer()

@router.callback_query(F.data == "calc_interest")
async def calc_interest(callback: CallbackQuery):
    await callback.message.answer(
        "📈 Сложный процент:\n\n"
        "`FV = PV * (1 + r/n)^(n*t)`\n\n"
        "Где:\n"
        "- FV — будущая стоимость\n"
        "- PV — текущая сумма\n"
        "- r — годовая ставка (в долях)\n"
        "- n — количество начислений в год\n"
        "- t — количество лет\n\n"
        "Пример: 1000 под 5% годовых на 3 года с начислением 1 раз в год = 1157.63"
    )
    await callback.answer()


@router.message(F.text)
async def texting_with_ai(message: Message):
    user_text = message.text.strip()

    await message.answer("Думаю над ответом...")

    reply = await ask_gpt(user_text, message.from_user.id)

    await message.answer(reply, parse_mode=ParseMode.MARKDOWN)