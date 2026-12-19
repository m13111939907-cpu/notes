from enum import Enum

from fastapi import FastAPI,Path
from typing import Annotated
app = FastAPI()

@app.get('/news/news_id/{news_id}')
async def get_new_id(
        news_id: Annotated[int,Path(ge=1,le=100)]
    ):
    print('走的id方法')
    return news_id


@app.get('/news/news_sort/{news_sort_name}')
async def get_new_sort(
        news_sort_name:Annotated[str,Path(max_length=10,min_length=2)]
    ):
    print('走的name方法')
    return news_sort_name

#带参数的路径操作和不带参数的，方法有顺序要求如果带参数的在上面就可能会覆盖这个不带参数的路径，因为python运行时从上往下，
#如果前缀都相同的话，那么会先声明到这个上面的方法，那么这个带参数的操作就会执行
#例子:
@app.get('/item/{item_id}')
def get_item_id(item_id:Annotated[str
,Path()]):
    return item_id

@app.get('/item/myitem')
def get_my_item():
    return 'this my item'

#Enum类型：指定参数只能是固定的几个
class MyModel(str,Enum):
    Yao = 'Yao_lao_ban'
    Huo = 'Huo_hua_hua'
    Ren = 'Qian-ye_ren'

@app.get('/item/enum/{my_enum}')
def get_my_enum(my_enum:Annotated[MyModel,Path()]):
    return f'my_enum:{my_enum}'


