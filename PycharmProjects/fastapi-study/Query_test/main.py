
from fastapi import FastAPI, Query
from typing import Annotated

app = FastAPI()

@app.get('/book')
async def get_book_info(
        price: Annotated[float, Query(ge=50, le=100)],#中文会乱码以后再说
        sort: Annotated[str, Query(max_length=255, min_length=5)] = 'python_explot'
    ):
    # 确保正确处理中文字符
    return {'price': price, 'sort': sort}


@app.get('/item/myitem')
async def get_my_item(#这里Query在Annotated中就不能写默认值了，写在最后
        name:Annotated[str,Query()]='yao_lao_ban'
):
    return name
#可为空
@app.get('/item/')
async def is_or_none(
        item_id:Annotated[int,Query()],
        q:Annotated[int|None,Query()] = None
):
    if q:
        return {'item_id':item_id,'q':q}
    return {'item_id':item_id}




