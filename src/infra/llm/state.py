from typing import Annotated, TypedDict

from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class IsValidUserRequestState(TypedDict):
    is_valid: bool
    comment: str


class ErrorMessageToUserState(TypedDict):
    code: str
    error_message: str


class MessageToUserState(TypedDict):
    message: str


class FindStaffFromUserMessageState(TypedDict):
    employee_saphr_id: int
    employee_fio: str


class GiviState(TypedDict):

    messages: Annotated[list[BaseMessage], add_messages]


    collected_data: dict  # результаты инструментов из [9517]

    # результат валидации шага [20eb]
    is_valid_user_request: IsValidUserRequestState

    error_message_to_user: ErrorMessageToUserState
    message_to_user: MessageToUserState
    # [48d1] Поиск сотрудника по т.н. или ФИО из запроса.
    # None означает что поиск завершился неудачей в текущем запросе
    find_staff_from_user_message_state: FindStaffFromUserMessageState | None
