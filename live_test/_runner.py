import asyncio
from typing import Callable, Awaitable

from langchain_core.messages import HumanMessage

from src.infra.llm.state import GiviState


def make_state(user_input: str) -> GiviState:
    return GiviState(
        messages=[HumanMessage(content=user_input)],
        employee_saphr_id=None,
        collected_data={},
        is_valid=None,
        error=None,
    )


async def run_loop(
    node_id: str,
    node_name: str,
    node_fn: Callable[[GiviState], Awaitable[dict]],
):
    print(f"=== [{node_id}] {node_name} ===")
    print("Ctrl+C — выход\n")

    while True:
        try:
            user_input = input(">>> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nВыход.")
            break

        if not user_input:
            continue

        state = make_state(user_input)
        try:
            result = await node_fn(state)
            print(f"    {result}\n")
        except NotImplementedError:
            print("    [узел ещё не реализован]\n")
        except Exception as e:
            print(f"    ERROR: {e}\n")
