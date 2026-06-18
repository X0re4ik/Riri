"""[20eb] validate_user_request — live test"""
import asyncio

from live_test._runner import run_loop
from src.infra.llm.nodes.validate_user_request import validate_user_request

asyncio.run(run_loop("20eb", "validate_user_request", validate_user_request))
