from src.shared.api import get_async_session
from sqlalchemy import text, bindparam

from typing import TypedDict


async def _find_is_beginner_property(*, saphr_id: int):

    async with get_async_session() as session:
        stmt_sql = """
        SELECT
            beginner_type_id AS "beginner_type_id"
        FROM
            public.staff_properties
        WHERE
            1 = 1
            AND saphr_id = :saphr_id;
        """

        stmt = text(stmt_sql).bindparams(
            bindparam("saphr_id", saphr_id),
        )

        cursor = await session.execute(stmt)

        row = cursor.mappings().first()

        if row is None:
            return None

        return row["beginner_type_id"]


class IsBeginnerTypedDict(TypedDict):
    is_beginner: bool
    comment: str


async def is_beginner(saphr_id: int) -> IsBeginnerTypedDict:
    """
    [205f] Является ли сотрудник новичком.

    Выполняет готовый SQL по т.н. сотрудника.
    Поле beggining_type: 1 = новичок 1-го месяца, 2 = новичок 2-го месяца, null = не новичок.

    Источник: public.staff_properties
    """

    beginner_property = await _find_is_beginner_property(
        saphr_id=saphr_id,
    )

    if beginner_property is None or beginner_property not in [1, 2]:
        return {
            "is_beginner": False,
            "comment": "Сотрудник не является новичком",
        }

    return {
        "is_beginner": True,
        "comment": f"Новичок {beginner_property}-ого месяца",
    }
