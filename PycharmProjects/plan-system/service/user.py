from fastapi import APIRouter, Body
from typing import Annotated
from sqlalchemy import insert
from utils.Session import get_async_session
from pydantic import BaseModel,Field
router = APIRouter(prefix='/api/user')

class User_model (BaseModel):
id :Field()



@router.post('/register')
def add_user(user:Annotated[User_model,Body()]):
    stmt = insert(user)
    get_async_session().scalars(stmt)


















