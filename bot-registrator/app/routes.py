from fastapi import APIRouter, Response, Request
from pydantic import BaseModel, Field
from typing import List
from db.crud import (
    create_user,
    create_lesson,
    reduce_spots,
    get_all_lessons,
    get_user_by_id,
    update_user,
    cancel_user_lesson,
    get_today_lessons,
    get_lesson_with_users
)
from datetime import date

router = APIRouter()


class UserModel(BaseModel):
    name: str = Field(..., min_length=2, max_length=20)
    email: str = Field(..., min_length=5)
    city: str
    birth: str
    phone: str
    user_id: int


class LessonCreate(BaseModel):
    title: str
    date: date
    spots: int
    link: str


class CancelLesson(BaseModel):
    user_id: int
    date: date


@router.post("/user/add")
async def user_add(data: UserModel):
    return await create_user(data.name, data.email, data.city, data.birth, data.phone, data.user_id)


@router.post("/lesson/add")
async def lesson_add(data: LessonCreate):
    return await create_lesson(data.title, data.date, data.spots, data.link)

@router.get("/lessons")
async def get_lessons():
    return await get_all_lessons()


@router.get("/lessons/today")
async def get_today():
    return await get_today_lessons()

@router.get("/admin/lesson/{lesson_date}")
async def admin_lesson_date(lesson_date: date):
    lesson = await get_lesson_with_users(lesson_date)

    if lesson:
        return {"status": "ok", "lesson": lesson}
    else:
        return {"status": "fail"}

@router.post("/lesson/cancel")
async def cancel_lesson(data: CancelLesson):
    res = await cancel_user_lesson(user_id=data.user_id, date_obj=data.date)

    if res:
        return {"status": "ok"}
    else:
        return {"status": "fail"}


@router.post("/lesson/register/{lesson_date}/{user_id}")
async def register_to_lesson(lesson_date: date, user_id: int):
    res = await reduce_spots(lesson_date, user_id)

    if res:
        return {"status": "ok", "message": "Запись успешно"}
    else:
        return {"status": "fail", "message": "Запись не успешна"}


@router.get("/users/{user_id}")
async def get_user_id(user_id: int):
    user = await get_user_by_id(user_id)
    lessons_data = [
        {"title": l.title, "date": l.date.isoformat()} for l in user.lessons
    ]

    return {
        "name": user.name,
        "email": user.email,
        "city": user.city,
        "birth": user.birthday,
        "phone": user.phone,
        "lessons": lessons_data
    }


@router.put("/users/{user_id}")
async def edit_user(user_id: int, data: dict):
    field, value = list(data.items())[0]

    user = await update_user(user_id, field, value)
    if not user:
        return {"status": "fail"}
    else:
        return {"status": "ok"}

# @router.get("/product/search/{title}")
# async def get_product_title(title: str):
#     return await get_product_by_title(title)


# @router.get("/orders")
# async def get_orders():
#     return await get_all_order()


# @router.get("/orders/{orders_id}")
# async def get_orders(orders_id: int):
#     return await get_order_by_id(orders_id)


# @router.post("/order/add")
# async def order_add(data: OrderCreateModel):
#     return await create_order(data.user_id, [item.model_dump() for item in data.items])


# @router.post("/webhook/fondy")
# async def fondy_callback(request: Request):
#     content_type = request.headers.get("content-type", "")

#     if "application/json" in content_type:
#         data = await request.json()
#     elif "application/x-www-form-urlencoded" in content_type:
#         form_data = await request.form()
#         data = dict(form_data)
#     else:
#         return Response(status_code=400, content="Unsupported content type")
    

#     fondy_order_id = data.get("order_id")
#     order_id = int(fondy_order_id.split("_")[1])

#     if data.get("order_status") == "approved":
#         await update_order_status(order_id, "done")
#     else:
#         await update_order_status(order_id, "fail")