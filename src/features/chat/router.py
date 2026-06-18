from fastapi import APIRouter
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from pydantic import BaseModel

from src.infra.llm.graph import build_graph
from src.infra.llm.state import GiviState
from src.shared.api.postgresql import get_async_connection

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    thread_id: str = "default"


class ChatResponse(BaseModel):
    reply: str
    thread_id: str


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    async with get_async_connection() as conn:
        checkpointer = AsyncPostgresSaver(conn)
        graph = build_graph(checkpointer=checkpointer)

        state = await graph.ainvoke(
            GiviState(messages=[HumanMessage(content=request.message)]),
            config={"configurable": {"thread_id": request.thread_id}},
        )

    if state.get("error_message_to_user"):
        reply = state["error_message_to_user"]["error_message"]
    elif state.get("message_to_user"):
        reply = state["message_to_user"]["message"]
    else:
        reply = "Не удалось получить ответ"

    return ChatResponse(reply=reply, thread_id=request.thread_id)
