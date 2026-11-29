from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import async_sessionmaker

from app.core.config import settings


engine = create_async_engine(settings.database_url,echo=False)

async_session_factory = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db():
    session = async_session_factory()
    try:
        yield session
    finally:
        await session.close()





