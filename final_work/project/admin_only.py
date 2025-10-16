from aiogram.filters import BaseFilter
from aiogram.types import Message
import os
from dotenv import load_dotenv

load_dotenv()

ADMIN = int(os.getenv('ADMIN'))

class IsAdmin(BaseFilter):
    async def __call__(self, message: Message):
        return message.from_user.id == ADMIN