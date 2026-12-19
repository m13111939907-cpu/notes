# 中间件
from fastapi import FastAPI,Request

app = FastAPI()


@app.middleware('http')#不能向函数的参数列表中传入参数，因为接受不到
async def test_middleware(request: Request,call_next):
    print('这是路径函数执行之前的执行的代码')
    response = await call_next(request)#这个等到路径函数执行完就返回这个返回值到这里
    print('这个路径函数执行完，返回之前执行的代码')
    return response

