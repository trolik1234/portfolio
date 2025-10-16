from aiogram import Router, F
from aiogram.types import Message, FSInputFile, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery
from forms import Registration, EditProfile, AddLesson
from aiogram.fsm.context import FSMContext
from aiogram.filters import BaseFilter
import httpx
from dotenv import load_dotenv
import os

load_dotenv()

ADMIN_ID = int(os.getenv("ADMIN_ID", "123456789")) 

class IsAdmin(BaseFilter):
    async def __call__(self, obj) -> bool:
        return obj.from_user.id == ADMIN_ID

API_URL = os.getenv("API_URL").rstrip("/")

router = Router()


@router.message(F.text == "/start")
async def start(message: Message, state: FSMContext):
    photo = FSInputFile("media/preview.jpg")

    await message.answer_photo(
        photo=photo,
        caption="👋 Привет! Это бот для записи на занятие в школу программирования itProger!\n\n"
                "Чтобы тебя зарегистрировать, нужно ответить на пару простых вопросов 📋\n\n"
                "Поехали! Как тебя зовут? 😊"
    )
    await state.set_state(Registration.name)


@router.message(Registration.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await message.answer(f"Отлично, {message.text}! 🎯\nТеперь введи свой email 📩")
    await state.set_state(Registration.email)


@router.message(Registration.email)
async def get_email(message: Message, state: FSMContext):
    email = message.text.strip()
    if "@" not in email or "." not in email:
        await message.answer("⚠️ Это не похоже на email. Попробуй ещё раз 📩")
        return
    await state.update_data(email=email)
    await message.answer("Супер! ✨ Из какого ты города? 🏙️")
    await state.set_state(Registration.city)


@router.message(Registration.city)
async def get_city(message: Message, state: FSMContext):
    await state.update_data(city=message.text)
    await message.answer("Спасибо! Осталось совсем чуть-чуть 😌\nКогда у тебя день рождения? 📅\nФормат: 01.01.2000")
    await state.set_state(Registration.birth)


@router.message(Registration.birth)
async def get_birthdate(message: Message, state: FSMContext):
    birth = message.text.strip()
    if "." not in birth or len(birth) < 8:
        await message.answer("🗓️ Введи дату рождения в формате: 01.01.2000")
        return
    await state.update_data(birth=birth)
    await message.answer("И финальный шаг! 🏁\nВведи, пожалуйста, номер телефона 📱")
    await state.set_state(Registration.phone)


@router.message(Registration.phone)
async def get_phone(message: Message, state: FSMContext):
    phone = message.text.strip()
    digits = phone.replace("+", "").replace("-", "").replace(" ", "")
    if not digits.isdigit() or len(digits) < 10:
        await message.answer("📞 Введи корректный номер телефона")
        return
    await state.update_data(phone=phone)

    data = await state.get_data()

    summary = (
        "🔎 Проверь данные перед регистрацией:\n\n"
        f"👤 Имя: {data['name']}\n"
        f"📧 Email: {data['email']}\n"
        f"🏙️ Город: {data['city']}\n"
        f"🎂 Дата рождения: {data['birth']}\n"
        f"📞 Телефон: {data['phone']}\n\n"
        "✅ Всё верно?"
    )

    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Да, всё верно ✅")],
            [KeyboardButton(text="Заполнить заново ❌")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

    await message.answer(summary, reply_markup=keyboard)
    await state.set_state(Registration.confirm)


@router.message(Registration.confirm)
async def get_confirm(message: Message, state: FSMContext):
    if message.text == "Да, всё верно ✅":
        data = await state.get_data()
        data["user_id"] = message.from_user.id

        # Reg
        async with httpx.AsyncClient() as client:
            res = await client.post(f"{API_URL}/user/add", json=data)

        if res.status_code == 200:
            await message.answer("🎉 Спасибо! Ты успешно зарегистрирован ✅")
        else:
            await message.answer("❗ Произошла ошибка при регистрации. Попробуй позже.")
    else:
        await message.answer("Окей! Давай начнём заново 🌀\nНапиши своё имя:")
        await state.set_state(Registration.name)

    await state.clear()


@router.message(F.text == "/calendar")
async def show_calendar(message: Message):
    async with httpx.AsyncClient() as client:
        res = await client.get(f"{API_URL}/lessons")
        lessons = res.json()

    if not lessons:
        await message.answer("❗ Произошла ошибка, нет уроков!")
        return
    
    buttons = []
    for lesson in lessons:
        label = f"{lesson['date']} ({lesson['spots']} мест)"
        btn = InlineKeyboardButton(text=label, callback_data=f"choose_date|{lesson['date']}")
        buttons.append([btn])

    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("Выберите дату, чтобы записаться на занятие 👇", reply_markup=kb)


@router.callback_query(F.data.startswith("choose_date"))
async def register_on_date(callback: CallbackQuery):
    date_str = callback.data.split("|")[1]
    user_id = callback.from_user.id

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{API_URL}/lesson/register/{date_str}/{user_id}")
        data = res.json()

    if data["status"] == "ok":
        await callback.message.answer("🎉 Вы успешно записались на занятие!")
    else:
        await callback.message.answer("❌ К сожалению, мест на эту дату больше нет.")

    await callback.answer()


@router.message(F.text == "/profile")
async def profile(message: Message):
    user_id = message.from_user.id

    async with httpx.AsyncClient() as client:
        res = await client.get(f"{API_URL}/users/{user_id}")

        if res.status_code != 200:
            await message.answer("Ошибка при получении")
            return
        
        user = res.json()

        profile_text = (
            f"<b>👤 Личный кабинет</b>\n\n"
            f"<b>Имя:</b> {user['name']}\n"
            f"<b>Email:</b> {user['email']}\n"
            f"<b>Город:</b> {user['city']}\n"
            f"<b>Дата рождения:</b> {user['birth']}\n"
            f"<b>Телефон:</b> {user['phone']}\n"
        )

        lesson_buttons = []
        if user.get("lessons"):
            profile_text += "\n<b>🗓 Записи на занятия:</b>\n"
            for lesson in user["lessons"]:
                profile_text += f"• {lesson['date']} — {lesson['title']}\n"

                lesson_buttons.append([
                    InlineKeyboardButton(text=f"❌ Отменить: {lesson['title']}", callback_data=f"cancel_lesson|{lesson['date']}")
                ])
        else:
            profile_text += "\n🗓 Вы пока не записаны на занятия."

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✏️ Редактировать", callback_data="edit_profile")],
        ] + lesson_buttons)

        await message.answer(profile_text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data.startswith("cancel_lesson"))
async def cancel_lesson_callback(callback: CallbackQuery):
    date_str = callback.data.split("|")[1]
    user_id = callback.from_user.id

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{API_URL}/lesson/cancel", json={"user_id": user_id, "date": date_str})
        data = res.json()

    if data["status"] == "ok":
        await callback.message.answer("🎉 Вы успешно отменили запись на занятие!")
    else:
        await callback.message.answer("❌ К сожалению, не удалось.")

    await callback.answer()


@router.callback_query(F.data == "edit_profile")
async def choose_field(callback: CallbackQuery):
    buttons = [
        [InlineKeyboardButton(text="Имя", callback_data="edit_field|name")],
        [InlineKeyboardButton(text="Email", callback_data="edit_field|email")],
        [InlineKeyboardButton(text="Город", callback_data="edit_field|city")],
        [InlineKeyboardButton(text="Дата рождения", callback_data="edit_field|birth")],
        [InlineKeyboardButton(text="Телефон", callback_data="edit_field|phone")],
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.answer("Что вы хотите изменить?", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("edit_field"))
async def edit_field(callback: CallbackQuery, state: FSMContext):
    field = callback.data.split("|")[1]
    await state.update_data(field=field)
    await callback.message.answer("Введите новое значение:")
    await state.set_state(EditProfile.new_value)
    await callback.answer()


@router.message(EditProfile.new_value)
async def save_new_value(message: Message, state: FSMContext):
    data = await state.get_data()
    field = data["field"]
    value = message.text.strip()

    async with httpx.AsyncClient() as client:
        res = await client.put(f"{API_URL}/users/{message.from_user.id}", json={field: value})

        if res.status_code == 200:
            await message.answer("🎉 Вы успешно отредактировали!")
        else:
            await message.answer("❌ К сожалению, не удалось.")

    await state.clear()


# Admin panel
@router.message(F.text == "/admin", IsAdmin())
async def admin_panel(message: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📅 Добавить урок", callback_data="admin_add")],
        [InlineKeyboardButton(text="👥 Кто записан?", callback_data="admin_check")]
    ])
    await message.answer("👨‍💼 Панель администратора", reply_markup=kb)

@router.callback_query(F.data == "admin_add", IsAdmin())
async def admin_add_lesson(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Введите название урока:")
    await state.set_state(AddLesson.title)
    await callback.answer()


@router.message(AddLesson.title, IsAdmin())
async def add_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text.strip())
    await message.answer("Введите дату урока (в формате ГГГГ-ММ-ДД):")
    await state.set_state(AddLesson.date)


@router.message(AddLesson.date, IsAdmin())
async def add_date(message: Message, state: FSMContext):
    await state.update_data(date=message.text.strip())
    await message.answer("Сколько мест доступно?")
    await state.set_state(AddLesson.spots)


@router.message(AddLesson.spots, IsAdmin())
async def add_spots(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("❌ Введите число")
        return
    await state.update_data(spots=int(message.text.strip()))
    await message.answer("Вставьте ссылку на урок:")
    await state.set_state(AddLesson.link)


@router.message(AddLesson.link, IsAdmin())
async def add_link(message: Message, state: FSMContext):
    await state.update_data(link=message.text.strip())
    data = await state.get_data()

    async with httpx.AsyncClient() as client:
        res = await client.post(f"{API_URL}/lesson/add", json=data)

    if res.status_code == 200:
        await message.answer("✅ Урок успешно добавлен!")
    else:
        await message.answer("❌ Ошибка при добавлении урока.")
    await state.clear()


@router.callback_query(F.data == "admin_check", IsAdmin())
async def ask_date(callback: CallbackQuery):
    await callback.message.answer("Введите дату (ГГГГ-ММ-ДД), чтобы узнать, кто записан:")
    await callback.answer()
    await callback.message.delete()


@router.message(F.text.regexp(r"\d{4}-\d{2}-\d{2}"), IsAdmin())
async def show_registrations(message: Message):
    date_str = message.text.strip()

    async with httpx.AsyncClient() as client:
        res = await client.get(f"{API_URL}/admin/lesson/{date_str}")
        data = res.json()

    if data["status"] != "ok":
        await message.answer("❌ Урок на эту дату не найден.")
        return

    lesson = data["lesson"]
    users = lesson["users"]
    text = f"<b>📅 {lesson['title']} — {lesson['date']}</b>\n🪑 Мест: {lesson['spots']}\n\n"

    if not users:
        text += "👤 Никто не записан."
    else:
        text += "👥 Записанные пользователи:\n"
        for u in users:
            text += f"• {u['name']} | {u['email']} | {u['phone']} | {u['city']}\n"

    await message.answer(text, parse_mode="HTML")