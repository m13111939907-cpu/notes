from click import echo
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import sessionmaker

ASYNC_DATABASE_URL = 'postgresql+asyncpg://kangzeran:070611@localhost:5432/user_address'
engine = create_async_engine(ASYNC_DATABASE_URL,echo= True)
async_sessionFactory = async_sessionmaker(bind=engine,
                   class_=AsyncSession,
                   expire_on_commit=False)
async def get_session():
    session = None
    try:
        session = async_sessionFactory()
    except Exception as e :
        print(e)
    finally:
        if session:
            await session.close()









