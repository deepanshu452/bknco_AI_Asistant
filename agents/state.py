from typing import Annotated, List, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class AgentState(TypedDict):
    """
    The state of the agent.
    
    Attributes:
        messages: chat history and current messages.
        documents: list of retrieved documents from RAG.
        query: search query.
        response: generated response.
    """
    messages: Annotated[List[BaseMessage], add_messages]
    documents: List[str]
    query: str
    response: str
