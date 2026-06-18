import psycopg
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from contextlib import asynccontextmanager
from typing import Any, AsyncGenerator

from src.shared.config import PROJECT_CONFIG

engine = create_async_engine(PROJECT_CONFIG.db.url, echo=False,)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def get_async_session(
    *,
    commit: bool = False,
    close: bool = False,
):
    async with async_session_maker() as session:
        try:
            yield session
            if commit:
                await session.commit()
        except Exception as e:
            await session.rollback()
            raise e
        finally:
            if close:
                await session.close()


@asynccontextmanager
async def get_async_connection() -> AsyncGenerator[psycopg.AsyncConnection, None]:
    async with await psycopg.AsyncConnection.connect(
        PROJECT_CONFIG.db.psycopg_url
    ) as conn:
        yield conn
