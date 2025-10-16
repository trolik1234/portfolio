from fastapi import APIRouter
from pydantic import BaseModel, Field

from db.crud import create_users, get_all_questions, status_update, check_status, get_all_questions_id

router = APIRouter()

class QuestionModel(BaseModel):
    user_id: int = Field(..., ge=0)
    desc: str = Field(..., min_length=5)
    lesson_title: str = Field(..., min_length=1, max_length=100)
    status: str = Field(..., min_length=1, max_length=10)

@router.post("/user/question/add")
async def question_add(data: QuestionModel):
    return await create_users(data.user_id, data.desc, data.lesson_title, data.status)

@router.get('/user/question/get')
async def question_get():
    return await get_all_questions()

@router.get('/user/question/update')
async def question_update(id_question: int):
    return await status_update(id_question=id_question)

@router.get('/user/question/check')
async def question_check(id_question: int):
    return await check_status(id_question=id_question)

@router.get('/user/question/get_id')
async def question_get_id():
    return await get_all_questions_id()