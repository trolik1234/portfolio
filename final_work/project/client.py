import httpx
import os
from dotenv import load_dotenv

load_dotenv()
API_URL = os.getenv("URL").rstrip('/')

async def user_question_add(user_id: int, desc: str, lesson_title: str, status: str) -> bool:
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(f'{API_URL}/user/question/add', json={"user_id": user_id, "desc": desc, "lesson_title": lesson_title, "status": status})
            return response.status_code == 200
        except Exception as e:
            print(e)
            return False

async def user_question_get():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f'{API_URL}/user/question/get')
            if response.status_code == 200:
                return response.json()
            else:
                return []
        except Exception as e:
            print(e)
            return []

async def user_question_update(id_question: int) -> bool:
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f'{API_URL}/user/question/update', params={'id_question': id_question})
            return response.status_code == 200
        except Exception as e:
            print(e)
            return False

async def user_question_check(id_question: int):
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f'{API_URL}/user/question/check', params={'id_question': id_question})
            if response.status_code == 200:
                return response.json()
            else:
                return None
        except Exception as e:
            print(e)
            return None

async def user_question_get_id():
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f'{API_URL}/user/question/get_id')
            if response.status_code == 200:
                return response.json()
            else:
                return []
        except Exception as e:
            print(e)
            return []