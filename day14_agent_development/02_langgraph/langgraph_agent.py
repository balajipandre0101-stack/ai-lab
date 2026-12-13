"""Day 14 - Activity 2: IT ticket agent using LangGraph."""

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

# 1. Mock IT ticket database
TICKETS = {
    "1042": {
        "status": "In Progress",
        "issue": "Laptop not starting",
    },
    "1043": {
        "status": "Resolved",
        "issue": "VPN connectivity",
    },
}


# 2. Define a typed tool
@tool
def check_ticket(ticket_id: str) -> str:
    """Check the status and issue details of an IT ticket."""

    if ticket_id not in TICKETS:
        raise ValueError(f"Ticket {ticket_id} was not found.")

    ticket = TICKETS[ticket_id]

    return (
        f"Ticket ID: {ticket_id}, Status: {ticket['status']}, Issue: {ticket['issue']}"
    )


tools = [check_ticket]


# 3. Define the agent node
def agent(state: MessagesState) -> dict:
    """Simulate model decisions using graph messages."""

    last_message = state["messages"][-1]

    # If the tool has returned a result, prepare final response.
    if isinstance(last_message, ToolMessage):
        result = str(last_message.content)

        if "Error:" in result:
            answer = f"I could not complete the lookup. {result}"
        else:
            answer = f"Here is your ticket information: {result}"

        print("Agent response:", answer)
        return {"messages": [AIMessage(content=answer)]}

    # Otherwise, decide to call the ticket lookup tool.
    request = str(state["messages"][0].content)
    ticket_id = request.split()[-1].strip("?.!,")

    print("Agent decision: Check ticket", ticket_id)

    tool_call = {
        "name": "check_ticket",
        "args": {"ticket_id": ticket_id},
        "id": "ticket_lookup_1",
        "type": "tool_call",
    }

    return {
        "messages": [
            AIMessage(
                content="I need to check the ticket.",
                tool_calls=[tool_call],
            )
        ]
    }


# 4. Handle tool errors safely
def handle_tool_error(error: Exception) -> str:
    """Convert tool exceptions into observations."""
    return f"Error: {error}"


# 5. Construct the LangGraph workflow
builder = StateGraph(MessagesState)

builder.add_node("agent", agent)
builder.add_node(
    "tools",
    ToolNode(tools, handle_tool_errors=handle_tool_error),
)
# Connect the workflow nodes
builder.add_edge(START, "agent")

builder.add_conditional_edges(
    "agent",
    tools_condition,
    {"tools": "tools", END: END},
)

builder.add_edge("tools", "agent")

# Compile the graph
app = builder.compile()


# 6. Execute test scenarios
def run_scenario(ticket_id: str) -> None:
    print("\n" + "=" * 50)
    print(f"CHECKING TICKET: {ticket_id}")
    print("=" * 50)

    result = app.invoke(
        {"messages": [HumanMessage(content=f"Check ticket {ticket_id}")]}
    )

    print("\nFinal output:")
    print(result["messages"][-1].content)


if __name__ == "__main__":
    run_scenario("1042")
    run_scenario("9999")
