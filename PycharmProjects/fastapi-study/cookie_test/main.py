#设置cookie登陆
from email import message

from fastapi import FastAPI, Header, UploadFile, File
from typing import Annotated

from starlette.responses import JSONResponse

app = FastAPI()

#获取前端发送的请求头中的token，授权登录
@app.get('/item')
async def set_cookie(token:Annotated[str,Header()]):
    return token

@app.get('/item')
async def get_file(file:Annotated[UploadFile,File()]):
    return file

#处理错误的方法：
@app.exception_handler(Exception)
async def handle_error(exc:Exception):
    return JSONResponse(status_code=404,
                        content={"message":f"{Exception}"})







