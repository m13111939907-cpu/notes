

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession


ASYNC_DATABASE_URL = 'postgresql+psycopg://kangzeran:070611@localhost:5432/user_address'
engine = create_async_engine(ASYNC_DATABASE_URL,echo=True)
async_sessionFactory = async_sessionmaker(bind=engine,
    class_=AsyncSession,
    expire_on_commit=False)


# class_=AsyncSession
# 明确告诉工厂：
# 我要生产的是异步会话，不是同步的！

# expire_on_commit=False（最关键！）
# 默认是 True，意思是：提交后，对象的所有字段都会失效，下次用必须重新查
# 异步环境下 必须设为 False，否则会报错！
# 异步不能在提交后自动加载数据





