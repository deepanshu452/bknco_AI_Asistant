from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, AsyncGenerator
from agents.main_agent import agent_executor
from langchain_core.messages import HumanMessage
import uvicorn
import json
import asyncio

app = FastAPI(
    title="BKNCO AI Assistant API",
    description="Backend for the BKNCO RAG-based AI Assistant",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    thread_id: Optional[str] = "default_thread"

class QueryResponse(BaseModel):
    query: str
    response: str
    documents: List[str]

@app.get("/")
async def root():
    return {"message": "BKNCO AI Assistant API is running"}

@app.post("/chat", response_model=QueryResponse)
async def chat(request: QueryRequest):
    try:
        initial_state = {
            "messages": [HumanMessage(content=request.query)],
            "query": request.query,
            "documents": [],
            "response": ""
        }
        
        config = {"configurable": {"thread_id": request.thread_id}}
        result = await agent_executor.ainvoke(initial_state, config=config)
        
        return QueryResponse(
            query=request.query,
            response=result["response"],
            documents=result.get("documents", [])
        )
    except Exception as e:
        error_msg = str(e).lower()
        # to check if token limit reached
        if any(keyword in error_msg for keyword in ["limit", "token", "length", "context"]):
            return QueryResponse(
                query=request.query,
                response="Something Went Wrong",
                documents=[]
            )
        raise HTTPException(status_code=500, detail=f"Server error: Token limit reached")

async def stream_generator(query: str, thread_id: str) -> AsyncGenerator[str, None]:
    """Generator for streaming events from LangGraph."""
    try:
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "query": query,
            "documents": [],
            "response": ""
        }
        config = {"configurable": {"thread_id": thread_id}}
        
        async for event in agent_executor.astream_events(initial_state, config=config, version="v2"):
            kind = event["event"]
            tags = event.get("tags", [])
            # Streaming LLM tokens only for the final response
            if kind == "on_chat_model_stream" and "final_response" in tags:
                chunk = event["data"]["chunk"]
                content = chunk.content
                if content:
                    yield f"data: {json.dumps({'type': 'token', 'content': content})}\n\n"
                
                # Check for token limit finishing reason
                if hasattr(chunk, "response_metadata") and chunk.response_metadata.get("finish_reason") == "length":
                    yield f"data: {json.dumps({'type': 'error', 'content': 'Context length exceeded at server side'})}\n\n"
                    return

            # Status updates for different stages
            elif kind == "on_chain_start":
                if event["name"] == "classify":
                    yield f"data: {json.dumps({'type': 'status', 'content': 'Analyzing your request...'})}\n\n"
                elif event["name"] == "retrieve":
                    yield f"data: {json.dumps({'type': 'status', 'content': 'Searching company documents...'})}\n\n"
                elif event["name"] == "generate":
                    yield f"data: {json.dumps({'type': 'status', 'content': 'Generating response...'})}\n\n"
                
            # Signal tool usage
            elif kind == "on_tool_start":
                tool_name = event.get('name', 'tool')
                yield f"data: {json.dumps({'type': 'status', 'content': f'Executing: {tool_name}...'})}\n\n"

        yield "data: [DONE]\n\n"

    except Exception as e:
        error_msg = str(e).lower()
        if any(keyword in error_msg for keyword in ["limit", "token", "length", "context"]):
            yield f"data: {json.dumps({'type': 'error', 'content': 'Something went wrong'})}\n\n"
        else:
            yield f"data: {json.dumps({'type': 'error', 'content': f'Internal Server Error: {str(e)}'})}\n\n"

@app.post("/chat/stream")
async def chat_stream(request: QueryRequest):
    """Endpoint for streaming chat responses."""
    return StreamingResponse(
        stream_generator(request.query, request.thread_id),
        media_type="text/event-stream",
        headers={
            "X-Accel-Buffering": "no",
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
