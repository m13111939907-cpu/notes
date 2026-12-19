
from typing import List
from sqlalchemy import String, DATE, ForeignKey, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from Plan import Plan

class Base (DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "user"

    id:Mapped[int] = mapped_column(primary_key=True,autoincrement=True)
    username:Mapped[str] = mapped_column(String(30),unique=True)
    hash_password:Mapped[str] = mapped_column(String(50))
    plans:Mapped[List['Plan']] = relationship(back_populates='user',cascade="all, delete-orphan")









