from contextlib import asynccontextmanager
import psycopg
from fastapi import FastAPI
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver

from src.features.chat.router import router as chat_router
from src.shared.api.postgresql import get_async_connection
from src.shared.config import PROJECT_CONFIG


@asynccontextmanager
async def lifespan(app: FastAPI):
    conn = await psycopg.AsyncConnection.connect(PROJECT_CONFIG.db.psycopg_url, autocommit=True)
    saver = AsyncPostgresSaver(conn=conn)
    await saver.setup()
    yield


app = FastAPI(title="Givi AI", lifespan=lifespan)

app.include_router(chat_router)
