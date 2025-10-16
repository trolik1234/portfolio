import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
import asyncio
from memory import get_user_messages, add_user_message
from user_mode import get_user_mode

load_dotenv()

client = AsyncOpenAI(api_key=os.getenv("OPEN_API_KEY"))

base_text = """Ты умный, доброжелательный и лаконичный Telegram-бот-помощник. Отвечай просто, понятно, но по делу. Если можешь — давай примеры. Избегай сухих определений и сложных слов, старайся говорить на языке пользователя. Если пользователь задаёт вопрос с ошибкой, не ругай, а мягко помоги переформулировать. Можешь немного шутить, если это уместно. Если вопрос требует разъяснения — уточни. Главное — быть полезным, а не умничать. Ты не просто ChatGPT, ты персональный AI-компаньон.

Всегда оформляй свои ответы в соответствии с Markdown-синтаксисом Telegram. Используй:
- **жирный текст** для важных понятий,
- *курсив* — для пояснений,
- `код` — для однострочных примеров,
- блоки ```python ... ``` — для кода,
- списки с помощью тире (- пункт),
- не используй слишком длинные строки без разбивки.
Ответы должны быть красиво отформатированы, читабельны и подходить для отправки в Telegram."""

async def ask_gpt(propmt: str, user_id: int) -> str:
    try:
        add_user_message(user_id, "user", propmt)

        messages = get_user_messages(user_id)

        mode = get_user_mode(user_id)

        if mode == "assistant":
            system_role = base_text
        elif mode == "translator":
            system_role = (
                "Ты профессиональный переводчик. Переводи любые входящие сообщения на английский язык. Переводи строго тот текст, что прислали. Нужен перевод только последнего сообщения именно от пользователя. Отвечай только переводом, без объяснений."
                "Сохраняй форматирование Markdown."
            )
        elif mode == "writer":
            system_role = (
                "Ты креативный писатель. Пиши интересные тексты на заданную тему. "
                "Используй выразительный язык, абзацы и Telegram Markdown."
            )
        elif mode == "accountant":
            system_role = (
                "Ты опытный бухгалтер и финансовый консультант. Отвечаешь на вопросы по:\n"
                "- налогам (в разных странах)\n"
                "- личным финансам\n"
                "- инвестициям и расчётам доходности\n"
                "- бюджетированию и управлению затратами\n\n"
                "Если вопрос связан с расчётами, приводи конкретные формулы и примеры. "
                "Отвечай понятно, структурировано и используй Markdown Telegram: списки, **жирный**, `код` и ```блоки```."
            )
        else:
            system_role = "Ты AI Telegram-бот."

        base_instructions = {"role": "system", "content": system_role}
        full_message = [base_instructions] + messages

        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=full_message
        )

        reply = response.choices[0].message.content
        add_user_message(user_id, "assistant", reply)

        return reply
    except Exception as e:
        return f"Error: {str(e)}"