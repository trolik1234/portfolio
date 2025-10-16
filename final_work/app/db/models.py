from sqlalchemy import Column, Integer, String, DateTime, Float
from datetime import datetime, timezone
from .connect import Base

class Courses(Base):
    __tablename__ = 'courses'

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    desc = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))

class UserQuestion(Base):
    __tablename__ = 'UserQ'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    desc = Column(String, nullable=False)
    lesson_title = Column(String, nullable=False)
    status = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now(timezone.utc))
