from typing import AsyncGenerator

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage, BaseMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.graph.state import CompiledStateGraph
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from src.shared.config import PROJECT_CONFIG

# proxyapi.ru proxies the native Google Gemini API — just swap the endpoint
_PROXYAPI_ENDPOINT = "https://api.proxyapi.ru/google"

GEMINI_PRO = "gemini-2.5-pro"
GEMINI_FLASH = "gemini-2.5-flash"


def make_llm(
    api_key: str,
    model: str = GEMINI_PRO,
    streaming: bool = False,
) -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=api_key,
        # redirect all requests through proxyapi.ru
        client_options={"api_endpoint": _PROXYAPI_ENDPOINT},
        streaming=streaming,
        max_output_tokens=8192,
    )


def build_graph(
    llm: ChatGoogleGenerativeAI,
    checkpointer: AsyncPostgresSaver,
) -> CompiledStateGraph:
    """
    Minimal LangGraph: single 'chat' node that calls the model.
    State = MessagesState — built-in accumulator (add_messages reducer).
    Checkpointer persists the full message history in PostgreSQL per thread_id.
    """

    def call_model(state: MessagesState) -> dict:
        response = llm.invoke(state["messages"])
        return {"messages": [response]}

    graph = StateGraph(MessagesState)
    graph.add_node("chat", call_model)
    graph.add_edge(START, "chat")
    graph.add_edge("chat", END)

    return graph.compile(checkpointer=checkpointer)


LLM = make_llm(
    api_key=PROJECT_CONFIG.llm.api_key,
)
