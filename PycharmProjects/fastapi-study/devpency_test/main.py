

from fastapi import FastAPI,Query,Path,Body,Depends
from typing import Annotated


app = FastAPI()

#依赖注入，可以是一个函数，可以是一个类


async def get_person_params(
        name:Annotated[str,Query()],
        age:Annotated[int,Path()],
        sex:Annotated[str,Body()]
):
    return {'name':name,
            'age': age,
            'sex':sex}

class Person:
    def __init__(self,name:Annotated[str,Query()],
                 age:Annotated[int,Path()],
                 sex:Annotated[str,Body()]):
        self.name = name
        self.age = age
        self.sex = sex

@app.get('/item')
async def get_p(param:Annotated[Person,Depends(Person)]):
    return param


#可以用yield

async def get_person_yield(
        name:Annotated[str,Query()],
        age:Annotated[int,Path()],
        sex:Annotated[str,Body()]
):
    yield {name,age,sex}

