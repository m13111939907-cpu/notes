from fastapi import FastAPI,status
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

app = FastAPI()

#进行pydantic返回值的数据校验：并且可以设置响应状态码
@app.post('/item/response',response_model=int)
async def get_response(item_res,status_code=status.HTTP_201_CREATED):
    return 111


#yield函数作为依赖，用于自动释放资源
#请求发来的时候，会执行前面的代码，作为依赖会yield之后的值注入路径操作函数中，最后响应完了，会执行yield后面的代码，
#一般是关闭资源
URL = ''
engine = create_async_engine(URL,pool_size=20,max_overflow=10,pool_pre_ping=True)
async_sessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
async def get_session():
    async_session = None
    try:
        async_session: AsyncSession = async_sessionLocal()
        #这里显式用了类型注解标记，可以让pyCharm快速提示，然后也可以帮助开发，时刻知道变量的类型
        yield async_session
    except Exception as e :
        print(e)
    finally :
        if async_session:
            await async_session.close()









