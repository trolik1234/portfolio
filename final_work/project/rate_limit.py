from aiogram import BaseMiddleware
import time

class RateLimitMiddleware(BaseMiddleware):
    def __init__(self, limit_seconds: float = 2.0):
        self.limit_seconds = limit_seconds
        self.user_timestamps = {}

    async def __call__(self, handler, message, data):
        user_id = message.from_user.id
        current_time = time.time()

        last_time = self.user_timestamps.get(user_id, 0)

        if current_time - last_time < self.limit_seconds:
            await message.answer(f'Wait a second |{self.limit_seconds}|')
            return

        self.user_timestamps[user_id] = current_time

        return await handler(message, data)