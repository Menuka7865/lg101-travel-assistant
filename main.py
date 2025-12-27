import asyncio
import uuid
from src.agent import graph
from langchain_core.messages import HumanMessage

async def run_agent():
    # Configuration with thread_id for memory
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    print(f"--- Starting Travel Assistant (Thread: {thread_id}) ---")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        user_input = input("User: ")
        if user_input.lower() in ["exit", "quit"]:
            break

        # Step streaming to show reasoning
        print("\n--- Agent Thinking ---")
        async for event in graph.astream({"messages": [HumanMessage(content=user_input)]}, config, stream_mode="values"):
            if "messages" in event:
                last_msg = event["messages"][-1]
                if last_msg.content:
                    # In 'values' mode, we get the state updates. 
                    # We print the AIMessage content when it's the final update for the turn.
                    pass
        
        # Display the final response
        state = graph.get_state(config)
        last_message = state.values["messages"][-1]
        
        if last_message.tool_calls:
            print(f"\n[Tool Calls]: {[tc['name'] for tc in last_message.tool_calls]}")
        
        print(f"\nAssistant: {last_message.content}")
        
        # Check for interrupts (Human-in-the-Loop)
        next_state = graph.get_state(config)
        if next_state.next:
            print(f"\n[INTERRUPT]: Agent is waiting to execute: {next_state.next}")
            confirm = input("Approve execution? (y/n/edit): ")
            if confirm.lower() == 'y':
                async for event in graph.astream(None, config, stream_mode="values"):
                    pass
                # Show result after tool execution
                final_state = graph.get_state(config)
                print(f"\nAssistant: {final_state.values['messages'][-1].content}")
            else:
                print("Action cancelled or needs edit.")

if __name__ == "__main__":
    asyncio.run(run_agent())
