from aiogram.fsm.state import StatesGroup, State

class QuestionMessage(StatesGroup):
    user_message = State()