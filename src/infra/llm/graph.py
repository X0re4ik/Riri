from src.infra.llm import LLM
from langgraph.graph import StateGraph, START, END
from langgraph.graph.state import CompiledStateGraph
import asyncio

from langchain_core.messages import HumanMessage

from .state import GiviState

from .nodes.validate_user_request import validate_user_request
from .nodes.find_user_info import find_user_info_from_message
from .nodes.find_staff_data import find_staff_data_from_db
from .nodes.invalid_topic import invalid_topic
from .nodes.staff_not_found import staff_not_found
from .nodes.response_by_staff import response_by_staff_to_user
from .nodes.error_find_user_data import error_find_user_data

# Построение графа
# === Построение узлов ===
builder = StateGraph(GiviState)
builder.add_node("[20eb]validate_user_request", validate_user_request)
builder.add_node("[3341]invalid_topic", invalid_topic)
builder.add_node("[48d1]find_user_info_from_message", find_user_info_from_message)
builder.add_node("[9517]find_staff_data_from_db", find_staff_data_from_db)
builder.add_node("[0d04]staff_not_found", staff_not_found)
builder.add_node("[5c08]response_by_staff_to_user", response_by_staff_to_user)
builder.add_node("[205b]error_find_user_data_from_db", error_find_user_data)
# === Построение узлов ===


# === Построение связей между узлами ===
builder.add_edge(START, "[20eb]validate_user_request")


# [20eb]validate_user_request -> [3341]invalid_topic
#                             -> [48d1]find_user_info_from_message
def tools_condition_20eb_to_3341_or_48d1(state: GiviState):
    is_valid_user_request = state["is_valid_user_request"]
    if is_valid_user_request["is_valid"]:
        return "[48d1]find_user_info_from_message"
    return "[3341]invalid_topic"


builder.add_conditional_edges(
    "[20eb]validate_user_request", tools_condition_20eb_to_3341_or_48d1
)


# [48d1]find_user_info_from_message -> [0d04]staff_not_found
#                                   -> [9517]find_staff_data_from_db
def tools_condition_48d1_to_0d04_or_9517(state: GiviState):
    error_message = state.get("error_message_to_user")
    find_staff_from_user_message_state = state.get("find_staff_from_user_message_state")
    if error_message and find_staff_from_user_message_state is None:
        return "[0d04]staff_not_found"
    return "[9517]find_staff_data_from_db"


builder.add_conditional_edges(
    "[48d1]find_user_info_from_message", tools_condition_48d1_to_0d04_or_9517
)


# [9517]find_staff_data_from_db -> [205b]error_find_user_data_from_db
#                               -> [5c08]response_by_staff_to_user
def tools_condition_9517_to_5c08_or_205b(state: GiviState):
    error_message = state.get("error_message_to_user")
    if error_message:
        return "[205b]error_find_user_data_from_db"
    return "[5c08]response_by_staff_to_user"


builder.add_conditional_edges(
    "[9517]find_staff_data_from_db", tools_condition_9517_to_5c08_or_205b
)

builder.add_edge("[205b]error_find_user_data_from_db", END)
builder.add_edge("[0d04]staff_not_found", END)
builder.add_edge("[3341]invalid_topic", END)
builder.add_edge("[5c08]response_by_staff_to_user", END)

# === Построение связей между узлами ===

# Компиляция
GRAPH = builder.compile()


def build_graph(checkpointer=None) -> CompiledStateGraph:
    return builder.compile(checkpointer=checkpointer)


async def main():

    response = await GRAPH.ainvoke(
        GiviState(
            messages=[HumanMessage("Какие признаки имеются у сотрудника т.н. 76434433")]
        )
    )

    print(response)


if __name__ == "__main__":
    asyncio.run(main())
