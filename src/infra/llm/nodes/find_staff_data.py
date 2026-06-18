import json
from typing import Callable, Awaitable

from langchain_core.messages import SystemMessage, ToolMessage, AIMessage

from src.infra.llm.state import GiviState
from src.infra.llm import LLM
from src.infra.llm.prompts import FIND_STAFF_DATA_SYSTEM
from src.infra.llm.tools.is_beginner import is_beginner
from src.infra.llm.tools.has_light_work import has_light_work
from src.infra.llm.tools.is_socially_protected import is_socially_protected
from src.infra.llm.tools.db_analysis import db_analysis

_TOOLS: list[Callable[..., Awaitable[dict]]] = [
    is_beginner,
    has_light_work,
    is_socially_protected,
    db_analysis,
]

_TOOL_MAP: dict[str, Callable] = {fn.__name__: fn for fn in _TOOLS}

_llm = LLM.bind_tools(_TOOLS)

MAX_ITERATIONS = 5


async def find_staff_data_from_db(state: GiviState) -> dict:
    """
    [9517] Сбор данных о сотруднике через ReAct-агента [2f63].

    LLM в режиме ReAct вызывает инструменты итеративно.
    Лимит: 5 итераций. При ошибке → error [23e7].

    LLM: ✅ (ReAct / bind_tools)
    Переходы:
      успех → response_by_staff_to_user [5c08]
      ошибка → error_find_user_data [23e7]
    """
    saphr_id = state["find_staff_from_user_message_state"]["employee_saphr_id"]
    system = FIND_STAFF_DATA_SYSTEM.format(saphr_id=saphr_id)
    messages = [SystemMessage(content=system), state["messages"][-1]]
    collected: dict = {}

    for i in range(MAX_ITERATIONS):
        response: AIMessage = await _llm.ainvoke(messages)
        messages.append(response)

        if not response.tool_calls:
            print(f"[9517] iteration {i+1}: no more tool calls, done")
            break

        for call in response.tool_calls:
            name = call["name"]
            args = call["args"]
            print(f"[9517] tool call: {name}({args})")

            tool_fn = _TOOL_MAP.get(name)
            if tool_fn is None:
                result = {
                    "error_message_to_user": {
                        "code": "find_staff_data_from_db",
                        "message": f"Не могу найти инструмент по названию: {name}",
                    }
                }
            else:
                result = await tool_fn(**args)
                collected[name] = result

            messages.append(
                ToolMessage(
                    content=json.dumps(result, ensure_ascii=False),
                    tool_call_id=call["id"],
                )
            )

    return {"collected_data": collected}
