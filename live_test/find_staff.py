"""[9517] find_staff_data_from_db — live test"""
import asyncio

from langchain_core.messages import HumanMessage

from src.infra.llm.state import GiviState
from src.infra.llm.nodes.find_staff_data import find_staff_data_from_db


def make_state(saphr_id: int, question: str) -> GiviState:
    return GiviState(
        messages=[HumanMessage(content=question)],
        employee_saphr_id=saphr_id,
        collected_data={},
        is_valid=None,
        error=None,
    )


async def main():
    print("=== [9517] find_staff_data_from_db ===")
    print("Ctrl+C — выход\n")

    try:
        saphr_id = int(input("saphr_id сотрудника: ").strip())
    except (ValueError, KeyboardInterrupt, EOFError):
        print("Некорректный saphr_id. Выход.")
        return

    print(f"Работаем с saphr_id={saphr_id}\n")

    while True:
        try:
            question = input(">>> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nВыход.")
            break

        if not question:
            continue

        state = make_state(saphr_id, question)
        try:
            result = await find_staff_data_from_db(state)
            print(f"    collected_data: {result.get('collected_data')}\n")
        except Exception as e:
            print(f"    ERROR: {e}\n")


asyncio.run(main())
