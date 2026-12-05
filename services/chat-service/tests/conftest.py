import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine,AsyncSession
from sqlalchemy import async_sessionmaker



from app.core.config import settings
from app.db.base import Base
from app.models.conversation_model import ConversationModel
from app.models.conversation_member_model import ConversationMemberModel
from app.models.message_model import MessageModel

DATABASE_TEST_URL = settings.database_test_url

@pytest_asyncio.fixture(scope="session")
async def test_engine():
    engine = create_async_engine(DATABASE_TEST_URL,echo=False)
    yield engine
    await engine.dispose()

@pytest_asyncio.fixture(scope="session")
async def setup_db(test_engine):
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture(scope="function")
async def db_session(test_engine,setup_db):
    async with test_engine.connect() as connection:

        transaction =await connection.begin()
        try:
            session_factory = async_sessionmaker(
                bind=connection,
                expire_on_commit=False,
                class_=AsyncSession,
                join_transaction_mode="create_savepoint")
            session = session_factory()
            yield session

        finally:
            if transaction.is_active:
                await transaction.rollback()








