from src.infra.llm.state import GiviState
from typing import Literal
from src.infra.llm.state import ErrorMessageToUserState

ReturnType = dict[Literal["error_message_to_user"], ErrorMessageToUserState]


async def invalid_topic(
    state: GiviState,
) -> dict[Literal["error_message_to_user"], ErrorMessageToUserState]:
    """
    [3341] Сообщение о некорректной теме вопроса.

    Сообщает пользователю, что агент не работает с данным типом вопросов.
    Приводит примеры валидных вопросов.

    LLM: ❌ (шаблонный ответ)
    Переходы: → __END__
    """
    return {
        "message_to_user": None,
        "error_message_to_user": {
            "code": "INVALID_TOPIC",
            "error_message": state["is_valid_user_request"]["comment"],
        }
    }
