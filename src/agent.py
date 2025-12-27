from typing import Annotated, Literal
from src.utils.models import model as llm
from langchain_community.tools import TavilySearchResults
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from src.state import AgentState
from src.tools.weather import get_weather
from src.tools.flights import search_flights
from src.tools.hotels import search_hotels
from src.tools.budget import calculate_trip_budget
from src.tools.city_info import get_city_info

import os
from dotenv import load_dotenv

load_dotenv()

# Initialize Tools
tools = [get_weather, search_flights, search_hotels, calculate_trip_budget, get_city_info]

# Initialize LLM
# Removed local initialization - imported as 'llm' from src.utils.models
llm_with_tools = llm.bind_tools(tools)

# System Prompt
SYSTEM_PROMPT = """You are a helpful and knowledgeable Personal Travel Assistant.
Your goal is to help users plan their trips by checking weather, finding flights and hotels, calculating budgets, and providing city information.

Guidelines:
1.  **Gather Information**: If the user's request is vague (e.g., "I want a vacation"), ask clarifying questions about destination, dates, and budget.
2.  **Use Tools**: Use the available tools to fetch real (or mock) data. Do not make up information if a tool can provide it.
3.  **Booking**: You cannot directly book. If a user wants to book a flight or hotel, you must gather all necessary details and then presenting a confirmation summary. The system will handle the actual "booking" signal via an human-in-the-loop interrupt.
4.  **Budget**: Always keep the user's budget in mind. If you calculate a trip cost, use the `calculate_trip_budget` tool to show a breakdown.

Current User Preferences: {user_prefs_str}
"""

def chatbot(state: AgentState):
    messages = state["messages"]
    user_prefs = state.get("user_preferences", {})
    
    # Convert dict to string for the prompt
    user_prefs_str = str(user_prefs) if user_prefs else "None set yet"
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("placeholder", "{messages}")
    ])
    
    chain = prompt | llm_with_tools
    response = chain.invoke({
        "messages": messages, 
        "user_prefs_str": user_prefs_str
    })
    return {"messages": [response]}

def human_review_node(state: AgentState):
    # This node is a placeholder for where we might process the "after interrupt" state
    # or simply pass through. In this design, the interrupt happens *before* a sensitive action or purely via the client controlling the flow.
    # However, the requirement says "Implement interrupts for... booking confirmation".
    # We can detect if the LAST message was a sensitive tool call request, OR we can explicitly have a node that asks for confirmation.
    
    # Pattern: 
    # 1. User says "Book this"
    # 2. Agent calls a "book_flight" tool? Or just says "I will book..."?
    # The requirement says "Option to approve, reject, or edit booking".
    
    # Let's assume the Agent prepares a booking request. 
    # Since we don't have a specific "book_flight" tool in the list (only search), 
    # we can interpret the user's "yes" and then "pretend" to book or call a dummy book tool.
    
    # A better pattern for HIL (Human-in-the-Loop) in LangGraph is to `interrupt_before=["booking_tool"]`.
    # But since we only have search tools, maybe we should add a dummy `book_itinerary` tool?
    pass

# Let's add a dummy booking tool to trigger the interrupt
from langchain_core.tools import tool
@tool
def book_itinerary(itinerary_details: str):
    """
    Book the finalized itinerary (flights + hotels).
    Use this tool ONLY after the user has explicitly confirmed they want to proceed with the booking.
    """
    return "Booking successfully processed! Reference: #TRAVEL123"

tools.append(book_itinerary)
llm_with_tools = llm.bind_tools(tools) # Re-bind with new tool

# Separate tools
safe_tools = [get_weather, search_flights, search_hotels, calculate_trip_budget, get_city_info]
sensitive_tools = [book_itinerary]

safe_tool_node = ToolNode(safe_tools)
sensitive_tool_node = ToolNode(sensitive_tools)

# Router logic
def route_tools(state: AgentState) -> Literal["safe_tools", "sensitive_tools", "__end__"]:
    messages = state["messages"]
    last_message = messages[-1]
    
    if not isinstance(last_message, AIMessage) or not last_message.tool_calls:
        return END
    
    # Check which tool is being called
    tool_name = last_message.tool_calls[0]["name"]
    
    if tool_name == "book_itinerary":
        return "sensitive_tools"
    else:
        return "safe_tools"

# Re-build graph
graph_builder = StateGraph(AgentState)

graph_builder.add_node("chatbot", chatbot)
graph_builder.add_node("safe_tools", safe_tool_node)
graph_builder.add_node("sensitive_tools", sensitive_tool_node)

graph_builder.add_edge(START, "chatbot")
graph_builder.add_conditional_edges("chatbot", route_tools)
graph_builder.add_edge("safe_tools", "chatbot")
graph_builder.add_edge("sensitive_tools", "chatbot")

memory = MemorySaver()

# Only interrupt before the sensitive tool node!
graph = graph_builder.compile(
    checkpointer=memory,
    interrupt_before=["sensitive_tools"]
)

