from langchain_community.tools.tavily_search import TavilySearchResults
from utils.config import Config
import os

# Ensure the environment variable is set for the tool
if Config.TAVILY_API_KEY:
    os.environ["TAVILY_API_KEY"] = Config.TAVILY_API_KEY

def get_web_search_tool():
    """
    Returns a configured Tavily search tool.
    Tavily is optimized for LLM agents, providing clean, search-engine results 
    that are ready for RAG or direct answer generation.
    """
    if not Config.TAVILY_API_KEY:
        print("WARNING: TAVILY_API_KEY not found in environment variables. Web search tool will not be available.")
        return None
        
    return TavilySearchResults(
        max_results=3,
        description="A search engine for CURRENT EVENTS and REAL-TIME news or Updates. "
                    "Use this tool if the query is related to BKNCO, Chartered Accountancy, "
                    "accounting, taxation, finance, audit, or related professional services. "
                    "If the query is about any other topic or not related to current events, "
                    "inform the user you are a BKNCO assistant."
    )

web_search_tool = get_web_search_tool()
