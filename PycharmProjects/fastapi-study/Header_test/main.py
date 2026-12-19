#请求头测试

from fastapi import FastAPI,Header
from typing import Annotated,List



app = FastAPI()

@app.get('/item')
async def get_header(
        item_name:Annotated[List[str],Header()]
):
    return {'item_name':item_name}


#如果是一个属性有多个值但是是同一个请求头的键的话，可以直接用list
#在请求头中的格式是'item_name:yao_lao_ban,huo_hua_hua'
#如果是请求头中的可以批量接收参数，可以用一个模型封装，写在路径处理中













