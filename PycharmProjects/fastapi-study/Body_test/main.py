from fastapi import FastAPI
from typing import Annotated

from fastapi.params import Body
from pydantic import BaseModel

app = FastAPI()

class Book(BaseModel):
    book_name:str
    book_author:str
    book_comeback:str
    book_price:float

@app.post('/book/add_book')
async def add_book(
        book:Annotated[Book,Body()]
):
    return book

#嵌套请求体
class Item(BaseModel):
    item_name:str
    item_num:int
    price:float
 
@app.post('/item/')
async def update_item(item:Annotated[Item,Body(embed=True)]):
    return item

