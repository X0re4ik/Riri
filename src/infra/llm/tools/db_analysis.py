from src.shared.api import get_async_session
from sqlalchemy import text, bindparam

from typing import TypedDict


async def _execute_sql(*, sql: str):

    async with get_async_session() as session:
        stmt_sql = sql

        stmt = text(stmt_sql)

        cursor = await session.execute(stmt)

        row = cursor.mappings().first()

        if row is None:
            return None

        return dict(row)


async def db_analysis(sql: str) -> dict:
    """
    [579b] Универсальный анализ БД — fallback если специализированные инструменты не покрыли вопрос.

    LLM составляет SELECT-запрос самостоятельно по схеме ниже.
    Требования к SQL:
      - Только SELECT
      - Обязательный фильтр: WHERE saphr_id = <значение>
      - Допустимые таблицы: staff_properties

    Таблица public.staff_properties:

    * PostgreSQL DDL:
        CREATE TABLE public.staff_properties (
            post_name varchar(50) NULL,
            urf_code_act varchar(50) NULL,
            saphr_id int4 NULL,
            emp_fio varchar(50) NULL,
            w_norm_worktime_h_val float4 NULL,
            beginner_type_id int4 NULL,
            social_protection_qty varchar(50) NULL,
            pse float4 NULL,
            tb_code int4 NULL,
            gosb_code varchar(50) NULL
        );

    * DBML:
        Table "staff_properties" {
            "post_name" varchar(50) [note: "Наименование должности"]
            "urf_code_act" varchar(50) [note: "Номер офиса, в котором сотрудник числится"]
            "saphr_id" int4 [note: "Табельный номер (т.н.) сотрудника. Уникален для каждого сотрудника"]
            "emp_fio" varchar(50) [note: "ФИО сотрудника, может повторятся"]
            "w_norm_worktime_h_val" float4 [note: "Количество рабочих часов в месяц (в час.)"]
            "beginner_type_id" int4 [note: "Признак новичка: 1 или 2 — новичок первого или второго месяца, null — не новичок"]
            "social_protection_qty" varchar(50) [note: "Количество признаков социальной защищенности"]
            "pse" float4 [note: "Количество ПШЕ (норма выработки за месяц): 1.0 — полный месяц, 0.5 — полмесяца или полдня весь месяц"]
            "tb_code" int4 [note: "Код территориального банка"]
            "gosb_code" varchar(50) [note: "Код ГОСБ-а"]
        }

    Args:
        sql: SELECT-запрос к таблице staff_properties с обязательным WHERE saphr_id = <значение>.

    Returns:
        dict: Ключи соответствуют колонкам из схемы выше,
            например {"saphr_id": 12345, "emp_fio": "Иванов И.И.", "pse": 1.0, ...}.
            Пустой dict если запись не найдена.
    """
    print(f"[579b] Execute: {sql}")
    res = await _execute_sql(sql=sql)

    return {} if res is None else res
