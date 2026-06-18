from src.infra.llm.state import GiviState
from langchain_core.messages import SystemMessage
from src.infra.llm import LLM
from src.infra.llm.prompts import VALIDATE_USER_REQUEST_SYSTEM

from langchain_core.output_parsers.pydantic import PydanticOutputParser
from langchain_core.prompts.chat import ChatPromptTemplate, ChatMessagePromptTemplate

from pydantic import BaseModel, Field

from src.infra.llm.state import IsValidUserRequestState
from typing import Literal

_ReturnType = dict[Literal["is_valid_user_request"], IsValidUserRequestState]


class ValidateUserRequestResponse(BaseModel):
    is_valid: bool = Field(
        ...,
        description="Является ли вопрос корректным для агента",
    )
    comment: str = Field(
        ...,
        description="Комментарии от агента с объяснением ответа на вопрос is_valid",
    )


async def validate_user_request(
    state: GiviState,
) -> _ReturnType:
    """
    [20eb] Валидация запроса пользователя.

    Валидный запрос одновременно:
      - содержит т.н. или ФИО сотрудника
      - связан с признаками сотрудника
      - касается только 1 конкретного сотрудника

    LLM: ✅
    Переходы:
      is_valid_user_request=True  → find_user_info_from_message [48d1]
      is_valid_user_request=False → invalid_topic [3341]
    """

    _llm = LLM.with_structured_output(ValidateUserRequestResponse)

    response: ValidateUserRequestResponse = await _llm.ainvoke(
        [
            SystemMessage(content=VALIDATE_USER_REQUEST_SYSTEM),
            state["messages"][-1],
        ]
    )

    print(f"[20eb] Response: {response}")

    return {
        "is_valid_user_request": {
            "is_valid": response.is_valid,
            "comment": response.comment,
        }
    }
