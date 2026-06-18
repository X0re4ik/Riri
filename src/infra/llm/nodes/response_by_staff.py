import json
from src.infra.llm.state import GiviState
from src.infra.llm.prompts import RESPONSE_BY_STAFF_SYSTEM
from src.infra.llm import LLM
from src.infra.llm.state import MessageToUserState
from langchain_core.messages import SystemMessage
from typing import Literal
from pydantic import BaseModel, Field

PositiveReturnType = dict[Literal["message_to_user"], MessageToUserState]


def _to_json_none_if_error(data: dict):
    try:
        return json.dumps(data)
    except Exception:
        return None


class StaffToUserResponse(BaseModel):
    answer: str = Field(
        ...,
        description="Ответ для пользователя в формате нескольких предложений по сотруднику",
    )


_llm = LLM.with_structured_output(StaffToUserResponse)


async def response_by_staff_to_user(state: GiviState) -> PositiveReturnType:
    """
    [5c08] Формирование финального ответа пользователю.

    LLM формирует ответ на основе данных из collected_data.
    Строгие критерии: TODO (лимит предложений и символов).

    LLM: ✅
    Переходы: → __END__
    """

    employee_fio = state["find_staff_from_user_message_state"]["employee_fio"]
    employee_saphr_id = state["find_staff_from_user_message_state"]["employee_saphr_id"]

    json_data = _to_json_none_if_error(state["collected_data"])

    if json_data is None:
        raise Exception()

    prompt = RESPONSE_BY_STAFF_SYSTEM.format(
        saphr_id=employee_saphr_id,
        fio=employee_fio,
        json_data=json_data,
    )

    response: StaffToUserResponse = await _llm.ainvoke(
        [
            SystemMessage(content=prompt),
            state["messages"][-1],
        ]
    )

    return {
        "error_message_to_user": None,
        "message_to_user": {
            "message": response.answer,
        }
    }
