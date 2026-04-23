import sys
import asyncio
from agents.main_agent import agent_executor
from langchain_core.messages import HumanMessage
from utils.config import Config

def run_api():
    import uvicorn
    import os
    from api.routes import app
    
    # Hugging Face Spaces uses port 7860 by default
    host = os.getenv("HOST", "0.0.0.0")
    # host = os.getenv("HOST", "127.0.0.1")
    port = int(os.getenv("PORT", 7860))
    
    print("\n" + "="*50)
    print("🚀 BKNCO AI Assistant API Starting")
    print(f"📡 URL: http://{host}:{port}")
    print(f"📝 Documentation: http://{host}:{port}/docs")
    print("="*50 + "\n")
    
    uvicorn.run(app, host=host, port=port)

async def run_cli(query: str):
    print(f"\nProcessing Query: {query}")
    print("-" * 30)
    
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "query": query,
        "documents": [],
        "response": ""
    }
    
    # Run the graph using ainvoke
    result = await agent_executor.ainvoke(initial_state)
    
    print("\nFINAL RESPONSE:")
    print(result["response"])

def main():
    if "--api" in sys.argv:
        run_api()
        return

    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = "Tell me about BK&CO's services."
        
    asyncio.run(run_cli(query))

if __name__ == "__main__":
    main()
