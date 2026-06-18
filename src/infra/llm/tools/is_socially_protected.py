from src.shared.api import get_async_session
from sqlalchemy import text, bindparam

from typing import TypedDict


async def _find_socially_protected_qty(*, saphr_id: int) -> int | None:

    async with get_async_session() as session:
        stmt_sql = """
        SELECT
            social_protection_qty AS "social_protection_qty"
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

        return row["social_protection_qty"]


class IsSociallyProtectedTypedDict(TypedDict):
    is_socially_protected: bool
    """True, если сотрудник имеет хотя бы один признак социальной защищённости."""

    comment: str
    """Человекочитаемое пояснение к результату."""

    count: int
    """Количество признаков социальной защищённости. 0 если данные не найдены."""


async def is_socially_protected(saphr_id: int) -> IsSociallyProtectedTypedDict:
    """
    [45fb] Является ли сотрудник социально защищённым.

    Args:
        saphr_id: Идентификатор сотрудника в SAP HR.

    Returns:
        Словарь с результатом проверки:
        - is_socially_protected (bool): True, если сотрудник имеет хотя бы
          один признак социальной защищённости.
        - count (int): Количество признаков социальной защищённости.
          0 если данные не найдены.
        - comment (str): Человекочитаемое пояснение к результату.
    """

    socially_protected_qty = await _find_socially_protected_qty(
        saphr_id=saphr_id,
    )

    if socially_protected_qty is None:
        return {
            "is_socially_protected": False,
            "count": 0,
            "comment": f"Информации по социальной защищенности сотружника т.н. {saphr_id} не найдено",
        }

    return {
        "is_socially_protected": True,
        "count": socially_protected_qty,
        "comment": f"Данный сотрудник социально защищен. Содержит {socially_protected_qty} признаков защищенности",
    }
