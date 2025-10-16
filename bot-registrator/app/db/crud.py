from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import delete, update, asc, desc
from .models import User, Lesson
from .connect import async_session
from datetime import date


async def create_user(name: str, email: str, city: str, birth: str, phone: str, user_id: int):
    async with async_session() as session:
        user = User(user_id=user_id, name=name, email=email, city=city, birthday=birth, phone=phone)
        session.add(user)
        
        await session.commit()
        await session.refresh(user)

        return user
    

async def create_lesson(title: str, date_obj: date, spots: int, link: str = ""):
    async with async_session() as session:
        lesson = Lesson(title=title, date=date_obj, spots=spots, link=link)
        session.add(lesson)
        
        await session.commit()
        await session.refresh(lesson)

        return lesson
    

async def get_today_lessons():
    today = date.today()
    async with async_session() as session:
        result = await session.execute(select(Lesson).options(selectinload(Lesson.users)).where(Lesson.date == today))
        lessons = result.scalars().all()

        data = []
        for lesson in lessons:
            users = [{"name": u.name, "user_id": u.user_id} for u in lesson.users]
            data.append({
                "title": lesson.title,
                "link": lesson.link,
                "users": users
            })

    return data


async def get_lesson_with_users(date_obj: date):
    async with async_session() as session:
        result = await session.execute(select(Lesson).options(selectinload(Lesson.users)).where(Lesson.date == date_obj))
        lesson = result.scalar_one_or_none()

        if lesson:
            users = [{"name": u.name, "user_id": u.user_id, "email": u.email, "city": u.city, "phone": u.phone} for u in lesson.users]
            return {
                "title": lesson.title,
                "date": lesson.date,
                "link": lesson.link,
                "spots": lesson.spots,
                "users": users
            }
        else:
            return None


async def get_all_lessons():
    async with async_session() as session:
        result = await session.execute(select(Lesson).order_by(Lesson.date))
        return result.scalars().all()


async def get_lesson_by_date(date_obj: date):
    async with async_session() as session:
        result = await session.execute(select(Lesson).where(Lesson.date == date_obj))
        return result.scalar_one_or_none()
    

async def reduce_spots(date_obj: date, user_id: int):
    async with async_session() as session:
        result = await session.execute(select(User).options(selectinload(User.lessons)).where(User.user_id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            return False

        result = await session.execute(select(Lesson).where(Lesson.date == date_obj))
        lesson = result.scalar_one_or_none()

        if not lesson or lesson.spots <= 0:
            return False
        
        if lesson in user.lessons:
            return False
        
        lesson.spots -= 1
        user.lessons.append(lesson)
        await session.commit()
        return True


async def cancel_user_lesson(user_id: int, date_obj: date):
    async with async_session() as session:
        result = await session.execute(select(User).options(selectinload(User.lessons)).where(User.user_id == user_id))
        user = result.scalar_one_or_none()

        if not user:
            return False
        
        for lesson in user.lessons:
            if lesson.date == date_obj:
                user.lessons.remove(lesson)
                lesson.spots += 1
                await session.commit()
                return True


async def get_user_by_id(user_id: int):
    async with async_session() as session:
        result = await session.execute(select(User).options(selectinload(User.lessons)).where(User.user_id == user_id))
        return result.scalar_one_or_none()


async def update_user(user_id: int, field: str, value: str):
    async with async_session() as session:
        result = await session.execute(select(User).where(User.user_id == user_id))
        user = result.scalar_one_or_none()
        if user is None:
            return None
        
        if field == "birth": field = "birthday"

        setattr(user, field, value)

        await session.commit()
        await session.refresh(user)

        return user

# async def create_product(title: str, desc: str, price: float, image_url: str):
#     async with async_session() as session:
#         product = Product(title=title, desc=desc, price=price, image_url=image_url)
#         session.add(product)
#         await session.commit()
#         await session.refresh(product)

#         return product


# async def get_all_product(order_by = "id", direction = "asc"):
#     async with async_session() as session:
#         column = getattr(Product, order_by, Product.id)
#         direction_fn = asc if direction == "asc" else desc

#         result = await session.execute(select(Product).order_by(direction_fn(column)))
#         return result.scalars().all()


# async def get_product_by_title(title: str):
#     async with async_session() as session:
#         result = await session.execute(select(Product).where(Product.title.ilike(f"%{title}%")))
#         return result.scalars().all()

    