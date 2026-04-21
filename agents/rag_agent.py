from agents.state import AgentState
from retrieval.hybrid_search import HybridSearchEngine
from retrieval.reranker import Reranker
from langchain_groq import ChatGroq
from utils.config import Config
from prompts.qa_prompt import QA_SYSTEM_PROMPT, DIRECT_SYSTEM_PROMPT
from tools.email_tool import send_contact_notification
from langgraph.prebuilt import ToolNode
import asyncio

search_engine = HybridSearchEngine(Config.STATIC_DIR)
reranker = Reranker(Config.RERANKER_MODEL)

tools = [send_contact_notification]
llm = ChatGroq(model=Config.LLM_MODEL, streaming=True)
classifier_llm = ChatGroq(model=Config.CLASSIFIER_MODEL, streaming=True) 
llm_with_tools = llm.bind_tools(tools).with_config({"tags": ["final_response"]})
tool_node = ToolNode(tools)

async def classify_node(state: AgentState):
    """Classify the query as RAG or Direct."""
    print(f"--- CLASSIFYING QUERY: {state.get('query')} ---")
    query = state.get("query", "")
    
    classification_prompt = f"""
    You are a query classifier for BK&CO.
    Analyze the user query and decide if it needs information from our company documents (RAG) or if it is a general greeting/direct conversation (Direct).
    
    Query: {query}
    
    Respond with ONLY one word: 'RAG' or 'Direct'.
    """
    
    # response = llm.invoke([("system", classification_prompt)])
    response = await classifier_llm.ainvoke([("system", classification_prompt)])
    decision = response.content.strip().upper()
    
    return {"response": decision}

def route_query(state: AgentState):
    """Route based on classification result."""
    if state.get("response") and "RAG" in state["response"]:
        return "retrieve"
    return "generate"

async def retrieve_node(state: AgentState):
    """Retrieve and rerank documents."""
    print("--- RETRIEVING & RERANKING ---")
    query = state.get("query", "")
    if not query and state["messages"]:
        query = state["messages"][-1].content
    
    # # Hybrid Search -- before async req
    # merged_docs = search_engine.search(query)

    # Hybrid Search (Sync, run in thread to avoid blocking)
    merged_docs = await asyncio.to_thread(search_engine.search, query)
    
    # Reranking (Sync, run in thread)
    final_docs = await asyncio.to_thread(reranker.rerank, query, merged_docs)
    
    return {
        "documents": [doc.page_content for doc in final_docs],
        "query": query
    }

async def generate_node(state: AgentState):
    """Generate final answer or call tools."""
    print("--- GENERATING ANSWER ---")
    query = state["query"]
    documents = state.get("documents", [])
    
    if documents:
        # uses RAG 
        context = "\n\n".join(documents)
        system_msg = QA_SYSTEM_PROMPT.format(context=context, query=query)
    else:
        # responds directly with LLM
        system_msg = DIRECT_SYSTEM_PROMPT

    # Use full message history for context
    messages = [("system", system_msg)] + state["messages"]
    
    # response = None
    # async for chunk in llm_with_tools.astream(messages):
    #     if response is None:
    #         response = chunk
    #     else:
    #         response += chunk
    response = await llm_with_tools.ainvoke(messages)
    
    print(f"RESPONSE CONTENT: {response.content[:50]}...")
    if hasattr(response, "tool_calls") and response.tool_calls:
        print(f"TOOL CALLS: {response.tool_calls}")

    return {
        "response": response.content,
        "messages": [response]
    }

def should_continue(state: AgentState):
    """Router to decide if we should call a tool or end."""
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return "end"
