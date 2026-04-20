from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from agents.state import AgentState
from agents.rag_agent import (
    retrieve_node, generate_node, tool_node, 
    should_continue, classify_node, route_query
)

def create_graph():
    workflow = StateGraph(AgentState)

    workflow.add_node("classify", classify_node)
    workflow.add_node("retrieve", retrieve_node)
    workflow.add_node("generate", generate_node)
    workflow.add_node("tools", tool_node)

    workflow.set_entry_point("classify")
    
    workflow.add_conditional_edges(
        "classify",
        route_query,
        {
            "retrieve": "retrieve",
            "generate": "generate"
        }
    )

    workflow.add_edge("retrieve", "generate")
    
    workflow.add_conditional_edges(
        "generate",
        should_continue,
        {
            "tools": "tools",
            "end": END
        }
    )
    
    workflow.add_edge("tools", "generate")

    memory = MemorySaver()

    return workflow.compile(checkpointer=memory)

agent_executor = create_graph()
