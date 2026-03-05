import os
import pydantic
from pydantic import Field
from sqlalchemy import Column, DateTime, Integer, String, ForeignKey, func, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import declarative_base as async_declarative_base
from sqlalchemy.ext.asyncio import async_sessionmaker
from typing import Union, Optional

# Асинхронный движок для aiohttp
PG_ASYNC_DSN = os.getenv('PG_ASYNC_DSN', 'postgresql+asyncpg://user:password@localhost:5432/advertisements_flask_db')
async_engine = create_async_engine(PG_ASYNC_DSN)
AsyncSessionLocal = async_sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)

# Синхронный движок для инициализации БД
PG_DSN = os.getenv('PG_DSN', 'postgresql://user:password@localhost:5432/advertisements_flask_db')
sync_engine = create_engine(PG_DSN)
Base = declarative_base()

class HTTPError(Exception):
    def __init__(self, status_code: int, message: Union[str, list, dict]):
        self.status_code = status_code
        self.message = message

class UserModel(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(200), nullable=False)
    ads = relationship('AdModel', back_populates='user')

class AdModel(Base):
    __tablename__ = 'advertisements'
    id = Column(Integer, primary_key=True)
    title = Column(String(50), nullable=False, index=True)
    description = Column(String(500), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    owner = Column(String(100), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    user = relationship('UserModel', back_populates='ads')

class CreateUserModel(pydantic.BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r'^\S+@\S+\.\S+$')
    password: str = Field(..., min_length=6)

class LoginUserModel(pydantic.BaseModel):
    email: str
    password: str

class CreateAdModel(pydantic.BaseModel):
    title: str = Field(..., min_length=1, max_length=50)
    description: str = Field(..., min_length=1, max_length=500)

class UpdateAdModel(pydantic.BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=50)
    description: Optional[str] = Field(None, min_length=1, max_length=500)

def init_db():
    Base.metadata.create_all(bind=sync_engine)

async def init_async_db():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)