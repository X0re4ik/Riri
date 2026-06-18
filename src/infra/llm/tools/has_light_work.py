from src.shared.api import get_async_session
from sqlalchemy import text, bindparam

from typing import TypedDict


async def _is_light_work(*, saphr_id: int) -> bool:

    async with get_async_session() as session:
        stmt_sql = """
        SELECT
            1
        FROM public.staff_properties
        WHERE
            1 = 1
            AND urf_code_act IS NOT NULL
            AND w_norm_worktime_h_val / 40 <> pse
            AND w_norm_worktime_h_val / 36 <> pse
            AND w_norm_worktime_h_val < 36
            AND w_norm_worktime_h_val > 20
            AND is_maternity_leave = FALSE
            AND saphr_id = :saphr_id
        LIMIT 1;
        """

        stmt = text(stmt_sql).bindparams(
            bindparam("saphr_id", saphr_id),
        )

        cursor = await session.execute(stmt)

        row = cursor.scalar_one_or_none()

        return row is not None


class HasLightWorkTypedDict(TypedDict):
    has_light_work: bool
    comment: str


async def has_light_work(sap_hr_id: int) -> HasLightWorkTypedDict:
    """
    [3da6] Имеется ли лёгкий труд у сотрудника.

    Готовый SQL по т.н. Определяется сочетанием нескольких полей в БД.

    Источник: staff_properties
    """

    res = await _is_light_work(
        saphr_id=sap_hr_id,
    )

    return {
        "has_light_work": res,
        "comment": "Легкий трудом считается работа не по выделенной ПШЕ",
    }
