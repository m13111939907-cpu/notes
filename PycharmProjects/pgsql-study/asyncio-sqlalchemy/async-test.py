from async_session_tool import async_sessionFactory
import asyncio



#写异步的必须在函数中才可以使用异步
#所有函数操作必须加await，Python 异步语法规定：所有 await 必须放在 async 函数里
#orm模型不变


async def main():
    async with async_sessionFactory() as session:
        pass









