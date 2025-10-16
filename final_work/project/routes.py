from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from admin_only import IsAdmin

from forms import QuestionMessage
from client import user_question_add, user_question_get, user_question_update, user_question_check, user_question_get_id

router = Router()

python_lessons = [('Вступ', 'Python — це мова програмування з простою та зрозумілою структурою. Її часто обирають новачки завдяки легкому синтаксису та великій кількості бібліотек.'),
                  ('Типи даних', 'У Python не потрібно вказувати тип змінної — він визначається автоматично. Основні типи: int, float, str, bool, list, dict.'),
                  ('Умовні оператори', 'Дозволяють виконувати код залежно від умови.')]
c_lessons = [('Вступ', 'C++ — це мова для створення високопродуктивних програм. Вона часто використовується у геймдеві, системному програмуванні та робототехніці.'),
             ('Типи даних', 'Потрібно вказувати тип змінної. Основні типи: int, float, double, char, bool.'),
             ('Умовні оператори', 'Код виконується залежно від умови.')]
java_lessons = [('Вступ', 'Java — це об’єктно-орієнтована мова, яку можна запускати на будь-якій платформі. Її часто використовують для Android-додатків та корпоративних систем.'),
                ('Типи даних', 'У Java потрібно вказувати тип. Основні: int, float, double, boolean, String.'),
                ('Умовні оператори', 'Перевіряють умови та виконують потрібний код.')]

@router.message(Command("start"))
async def welcome_message(message: Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text='Python', callback_data='python:1')],
            [InlineKeyboardButton(text='C++', callback_data='c++:1')],
            [InlineKeyboardButton(text='Java', callback_data='java:1')]
        ]
    )
    await message.answer('✌️Welcome!\n Choose the course that you wanna know:', reply_markup=keyboard)

@router.callback_query(F.data.startswith("python"))
async def choose_lesson(callback: CallbackQuery, state: FSMContext):
    step = int(callback.data.split(':')[1])
    buttons = []
    text = f'{python_lessons[step - 1][0]}\n\n{python_lessons[step - 1][1]}'

    if step < 3:
        buttons.append(InlineKeyboardButton(text='NEXT▶️', callback_data=f'python:{step + 1}'))

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        buttons,
        [InlineKeyboardButton(text='🤔Add question?', callback_data=f'quest:python:{step}')]
    ])
    await callback.message.answer(text, reply_markup=keyboard)
    await callback.answer()
    await state.clear()

@router.callback_query(F.data.startswith("c++"))
async def choose_lesson(callback: CallbackQuery, state: FSMContext):
    step = int(callback.data.split(':')[1])
    buttons = []
    text = f'{c_lessons[step - 1][0]}\n\n{c_lessons[step - 1][1]}'

    if step < 3:
        buttons.append(InlineKeyboardButton(text='NEXT▶️', callback_data=f'c++:{step + 1}'))

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        buttons,
        [InlineKeyboardButton(text='🤔Add question?', callback_data=f'quest:c++:{step}')]
    ])
    await callback.message.answer(text, reply_markup=keyboard)
    await callback.answer()
    await state.clear()

@router.callback_query(F.data.startswith("java"))
async def choose_lesson(callback: CallbackQuery, state: FSMContext):
    step = int(callback.data.split(':')[1])
    buttons = []
    text = f'{java_lessons[step - 1][0]}\n\n{java_lessons[step - 1][1]}'

    if step < 3:
        buttons.append(InlineKeyboardButton(text='NEXT▶️', callback_data=f'java:{step + 1}'))

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        buttons,
        [InlineKeyboardButton(text='🤔Add question?', callback_data=f'quest:java:{step}')]
    ])
    await callback.message.answer(text, reply_markup=keyboard)
    await callback.answer()
    await state.clear()

@router.callback_query(F.data.startswith("quest"))
async def question_handler(callback: CallbackQuery, state: FSMContext):
    _, title, index = callback.data.split(':', 2)
    await state.update_data(subject=title)
    await state.update_data(index=int(index) - 1)
    await callback.message.answer('Write your question')
    await state.set_state(QuestionMessage.user_message)

@router.message(QuestionMessage.user_message, F.text)
async def m_handler(message: Message, state: FSMContext):
    await state.update_data(user_message=message.text)
    data = await state.get_data()
    user_id = message.from_user.id
    title = data['subject']
    user_message = data['user_message']
    try:
        if title == 'python':
            sub_title = python_lessons[data['index']][0]
            if await user_question_add(user_id=user_id, desc=user_message, lesson_title=sub_title, status='open'):
                await message.answer('yuor questin sucessful sent! Wait the answer 🕰')
            else:
                await message.answer('⚠️!something wrong!⚠️')
        elif title == 'c++':
            sub_title = c_lessons[data['index']][0]
            if await user_question_add(user_id=user_id, desc=user_message, lesson_title=sub_title, status='open'):
                await message.answer('yuor questin sucessful sent! Wait the answer 🕰')
            else:
                await message.answer('⚠️!something wrong!⚠️')
        elif title == 'java':
            sub_title = java_lessons[data['index']][0]
            if await user_question_add(user_id=user_id, desc=user_message, lesson_title=sub_title, status='open'):
                await message.answer('yuor questin sucessful sent! Wait the answer 🕰')
            else:
                await message.answer('⚠️!something wrong!⚠️')
    except Exception as e:
        print(e)
    await state.clear()

@router.message(IsAdmin(), Command('messages'))
async def messages_handler(message: Message):
    data_db = await user_question_get()
    if data_db:
        main_text = '\n\n'
        for items in data_db:
            if items['status'] != 'open':
                continue
            text = f'ID: {items['id']}, lesson: {items['lesson_title']} write -- <a href="tg://user?id={items['user_id']}">WRITE</a>\n{items['desc']}\n'
            main_text += text
        if main_text.strip():
            await message.answer(f'list of question: \n{main_text}', parse_mode='HTML')
        else:
            await message.answer('While you dont have question')
    else:
        await message.answer('While you dont have question')

@router.message(IsAdmin(), F.text.startswith('/answer'))
async def answer_handler(message: Message):
    try:
        if len(message.text.split(' ', 1)) == 2:
            data_db = await user_question_get_id()
            q_id = int(message.text.split(' ', 1)[1])
            status = await user_question_check(q_id)
            if q_id in data_db:
                if status == 'open':
                    if await user_question_update(q_id):
                        await message.answer('The message notice like "close". ❌')
                    else:
                        await message.answer('⚠️something wrong with connect!⚠️')
                else:
                    await message.answer('The message already closed')
            else:
                await message.answer('We dont have this id.\nYou can see all available questions /messages')
        else:
            await message.answer('You should write the id(number).\nYou can see all available questions /messages')
    except Exception as e:
        print(e)
        await message.answer('⚠️you wrote incorrect id!⚠️')

