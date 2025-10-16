from sqlalchemy import Column, Integer, String, DateTime, Table, ForeignKey, Date
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .connect import Base

registrations_table = Table(
    "registrations",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id")),
    Column("lesson_id", Integer, ForeignKey("lessons.id")),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, unique=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    city = Column(String, nullable=False)
    birthday = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

    lessons = relationship("Lesson", secondary=registrations_table, back_populates="users")


class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True)
    date = Column(Date, nullable=False)
    title = Column(String, nullable=False)
    link = Column(String, nullable=True)
    spots = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

    users = relationship("User", secondary=registrations_table, back_populates="lessons")