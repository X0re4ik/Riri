from langchain_core.messages import SystemMessage
from pydantic import BaseModel, Field
from sqlalchemy import text, bindparam

from src.infra.llm.state import GiviState
from src.infra.llm import LLM
from src.infra.llm.prompts import FIND_USER_INFO_SYSTEM
from src.shared.api import get_async_session
from src.infra.llm.state import FindStaffFromUserMessageState, ErrorMessageToUserState
from typing import Literal

_PositiveReturnType = dict[
    Literal["find_staff_from_user_message_state"], FindStaffFromUserMessageState
]

_NegativeReturnType = dict[Literal["error_message_to_user"], ErrorMessageToUserState]


class FindUserInfoResponse(BaseModel):
    fio: str | None = Field(
        ...,
        description="Name as written in the question (full or partial), or null if not mentioned",
    )
    saphr_id: int | None = Field(
        ...,
        description="Employee tab number (integer), or null if not mentioned",
    )


_llm = LLM.with_structured_output(FindUserInfoResponse)


async def _find_by_saphr_id(saphr_id: int) -> int | None:
    sql_stmt = """
    SELECT
        saphr_id AS "saphr_id"
    FROM
        public.staff_properties
    WHERE
        1 = 1
        AND saphr_id = :saphr_id
    LIMIT 1
    """

    async with get_async_session() as session:
        stmt = text(sql_stmt).bindparams(bindparam("saphr_id", saphr_id))
        cursor = await session.execute(stmt)
        row = cursor.mappings().first()
        return row["saphr_id"] if row else None


async def _find_by_fio(fio: str) -> int | None:
    sql_stmt = """
        SELECT
            saphr_id AS "saphr_id"
        FROM
            public.staff_properties
        WHERE
            1 = 1
            AND lower(emp_fio) LIKE :fio
        LIMIT 1
    """
    async with get_async_session() as session:
        stmt = text(sql_stmt).bindparams(bindparam("fio", f"%{fio.lower()}%"))
        cursor = await session.execute(stmt)
        row = cursor.mappings().first()
        return row["saphr_id"] if row else None


async def _find_user_by_saphr_id(saphr_id: int) -> tuple[int, str]:
    sql_stmt = """
    SELECT
        saphr_id AS "saphr_id",
        emp_fio AS "fio"
    FROM
        public.staff_properties
    WHERE
        1 = 1
        AND saphr_id = :saphr_id
    LIMIT 1
    """

    async with get_async_session() as session:
        stmt = text(sql_stmt).bindparams(bindparam("saphr_id", saphr_id))
        cursor = await session.execute(stmt)
        row = cursor.mappings().one()
        return (row["saphr_id"], row["fio"])


async def find_user_info_from_message(
    state: GiviState,
) -> _PositiveReturnType | _NegativeReturnType:
    """
    [48d1] Поиск сотрудника по т.н. или ФИО из запроса.

    LLM: ✅
    Переходы:
      найден     → find_staff_data_from_db [9517]
      не найден  → staff_not_found [0d04]
    """
    response: FindUserInfoResponse = await _llm.ainvoke(
        [
            SystemMessage(content=FIND_USER_INFO_SYSTEM),
            state["messages"][-1],
        ]
    )

    print(f"[48d1] extracted: {response}")

    if response.fio is None and response.saphr_id is None:
        return {
            "find_staff_from_user_message_state": None,
            "error_message_to_user": {
                "code": "find_user_info_from_message",
                "error_message": "Не смог определить т.н. или ФИО сотрудника",
            }
        }

    # Проверяем на наличие пользователя в БД
    resolved: int | None = None
    if response.saphr_id is not None:
        print(f"[48d1] Поиск по saphr_id ({response.saphr_id})")
        resolved = await _find_by_saphr_id(response.saphr_id)
    if resolved is None and response.fio:
        print(f"[48d1] Поиск по fio ({response.fio})")
        resolved = await _find_by_fio(response.fio)

    if resolved is None:
        return {
            "find_staff_from_user_message_state": None,
            "error_message_to_user": {
                "code": "find_user_info_from_message",
                "error_message": "Не смог найти в своей базе такого сотрудника",
            }
        }

    saphr_id, fio = await _find_user_by_saphr_id(
        saphr_id=resolved,
    )

    return {
        "find_staff_from_user_message_state": {
            "employee_saphr_id": saphr_id,
            "employee_fio": fio,
        }
    }
