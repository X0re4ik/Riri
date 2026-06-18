"""
Живое тестирование узлов агента Givi.
Запуск: uv run python test_live.py
"""

import asyncio
from langchain_core.messages import HumanMessage

from src.infra.llm.state import GiviState
from src.infra.llm.nodes.validate_user_request import validate_user_request


def make_state(user_input: str) -> GiviState:
    return GiviState(
        messages=[HumanMessage(content=user_input)],
        employee_tab_number=None,
        collected_data={},
        is_valid=None,
        error=None,
    )


async def main():
    print("=== Givi live test ===")
    print("Узел: [20eb] validate_user_request")
    print("Выход: ctrl+c\n")

    while True:
        try:
            user_input = input("Вопрос: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nВыход.")
            break

        if not user_input:
            continue

        state = make_state(user_input)
        result = await validate_user_request(state)

        is_valid = result.get("is_valid")
        mark = "✅ валидный" if is_valid else "❌ не валидный"
        print(f"  → {mark}\n")


if __name__ == "__main__":
    asyncio.run(main())
