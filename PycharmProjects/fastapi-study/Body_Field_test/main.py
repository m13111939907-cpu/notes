from fastapi import FastAPI, Path
from typing import Annotated

from fastapi.params import Body
from pydantic import BaseModel,Field
app = FastAPI()

class Book(BaseModel):
    book_name:str = Field(max_length=20,min_length=2)
    book_author:str = Field(max_length=10,min_length=2)
    book_comeback:str = Field(default='ze_ran_kang_comeout')
    book_price:float = Field(gt = 0)

@app.post('/book/add_book')
async def add_book(
        book:Annotated[Book,Body()]
):
    return book

class Person(BaseModel):
    name:str = Field(max_length=10)
    age:int = Field(ge=0,le=100)
    gender:str = Field(max_length=3)
    describe:str|None  = Field(default=None)
#如果是在这个field中设置默认值的话，你可以在Field中设置默认值了


@app.post('/item/user')
async def get_user(
        person:Annotated[Person,Body()]
):
    if person:
        return  person.model_dump()#这个函数是把模型对象转化为字典或者json
    return None


#数据校验：正则表达式：pattern="^fixedquery$" pattern写在Body()中
@app.get('/reg/name/{reg_name}')
def check_pattern(
        reg_name:Annotated[str,Path(pattern='^yao_lao_ban$')]
):
    return f'name = {reg_name}'

@app.get('/reg/age/{age}')
def check_pattern(
        age:Annotated[int,Path(pattern='^\\d+$')]
):
    return f'age = {age}'






