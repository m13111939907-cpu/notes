from typing import List, Annotated

from pwdlib import PasswordHash
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from session_util import get_session
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String


#第二次写安全校验，按照自己的思路写

#先准备好基本的方法，首先是加密密码，根据用户名获取密码，最后核对密码
ALGORITHM = 'HS256'
SECURITY_KEY = '9d58d8b2e9ee2cd981271609560bd0ca5a1c7a190628c713e32f4f7eb3ba6835'
passwordHash = PasswordHash().recommended()
DUMMY_HASH = passwordHash.hash("dummypassword")

class WebUser(BaseModel):
    username: str | None
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None

class WebDbUser(WebUser):
    password:str|None

class Token(BaseModel):
    access_token:str
    token_type:str

class SqlUser(DeclarativeBase):
    __tablename__ = "user"

    id:Mapped[int] = mapped_column(primary_key=True,autoincrement=True)
    username:Mapped[str] = mapped_column(String(30),unique=True)
    hash_password:Mapped[str] = mapped_column(String(50))



async def get_hash_code(password:str)->str:
    '''
    加密密码
    :param password:
    :return:
    '''
    return passwordHash.hash(password)


async def get_user(username:str,db:AsyncSession)->SqlUser|None:
    '''
    根据用户名得到当前的用户，用于之后的核对
    :param username:
    :param db:
    :return:
    '''
    sql_user = None
    stmt = select(SqlUser).where(SqlUser.username == username)
    res = await db.scalars(stmt)
    if res:
        sql_user = res.one()
    return sql_user





async def verify_user(db_password,plain_password:str):
    '''
    根据数据库密码与原文密码进行核对
    :param db_password:
    :param plain_password:
    :return:
    '''
    return passwordHash.verify(plain_password,db_password)



async def create_token():








