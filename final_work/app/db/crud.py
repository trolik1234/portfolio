from sqlalchemy import asc, desc, update
from sqlalchemy.future import select

from .models import UserQuestion
from .connect import async_session

async def create_users(user_id: int, desc: str, lesson_title: str, status: str):
    async with async_session() as session:
        question = UserQuestion(user_id=user_id, desc=desc, lesson_title=lesson_title, status=status)
        session.add(question)
        await session.commit()
        await session.refresh(question)

        return question

async def get_all_questions():
    order_by = 'id'
    async with async_session() as session:
        column = getattr(UserQuestion, order_by, UserQuestion.id)

        result = await session.execute(select(UserQuestion).order_by(asc(column)))
        return result.scalars().all()

async def status_update(id_question: int):
    async with async_session() as session:
        await session.execute(update(UserQuestion).where(UserQuestion.id == id_question).values(status='close'))
        await session.commit()

async def check_status(id_question: int):
    async with async_session() as session:
        result = await session.execute(select(UserQuestion.status).where(UserQuestion.id == id_question))
        return result.scalars().first()

async def get_all_questions_id():
    order_by = 'id'
    async with async_session() as session:
        column = getattr(UserQuestion, order_by, UserQuestion.id)

        result = await session.execute(select(UserQuestion.id).order_by(asc(column)))
        return result.scalars().all()




