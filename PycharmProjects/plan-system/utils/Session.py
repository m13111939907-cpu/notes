from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine, AsyncSession

ASYNC_DATABASE_URL = 'postgresql+asyncpg://kangzeran:070611@localhost:5432/myplan_system'

async_engine = create_async_engine(ASYNC_DATABASE_URL,echo=True)



AsyncSessionLocal = async_sessionmaker(bind = async_engine,
                                       class_=AsyncSession,
                                       autoflush=False,
                                       expire_on_commit=False)
async def get_async_session():
    async with AsyncSessionLocal() as async_session :
        try:
            yield async_session
            await async_session.commit()
        except Exception:
            print('获取连接会话失败')
        finally:
            await async_session.close()






