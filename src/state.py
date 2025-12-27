from typing import Annotated, TypedDict, List
from langgraph.graph.message import AnyMessage, add_messages

class AgentState(TypedDict):
    messages: Annotated[List[AnyMessage], add_messages]
    user_preferences: dict
    current_trip_plan: dict
