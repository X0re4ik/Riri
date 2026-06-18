"""
[48d1] find_user_info_from_message — integration tests (real LLM + real DB).

Run: make test-find-user
"""

import pytest
from langchain_core.messages import HumanMessage

from src.infra.llm.state import GiviState
from src.infra.llm.nodes.find_user_info import find_user_info_from_message


def state(question: str) -> GiviState:
    return GiviState(
        messages=[HumanMessage(content=question)],
        employee_saphr_id=None,
        collected_data={},
        is_valid=None,
        error=None,
    )


FOUND = True
NOT_FOUND = False
