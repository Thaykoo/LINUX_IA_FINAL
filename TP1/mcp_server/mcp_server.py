#!/usr/bin/env python3
"""
MCP Server simplifié pour OpenWebUI Agents
Version FastAPI + stdio compatible avec MCP
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import json
import os
import sys
import subprocess
from typing import Optional, List
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="MCP Agents Server", version="1.0.0")

# Configuration
CHROMA_COLLECTION_NAME = "llm_tp_collection"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LITELLM_BASE_URL = os.getenv("LITELLM_BASE_URL", "http://localhost:4000")
DATA_DIR = "/app/data"

# Models
class ToolCall(BaseModel):
    name: str
    arguments: dict

class ToolResult(BaseModel):
    content: str
    is_error: bool = False

# ============================================================================
# Tools Implementation
# ============================================================================

def rag_search(query: str, n_results: int = 3) -> dict:
    """Search in ChromaDB"""
    try:
        import chromadb
        
        client = chromadb.EphemeralClient()
        
        try:
            collection = client.get_collection(name=CHROMA_COLLECTION_NAME)
        except Exception as e:
            return {"error": f"Collection not found: {str(e)}"}
        
        # Generate embedding
        response = httpx.post(
            f"{OLLAMA_BASE_URL}/api/embeddings",
            json={"model": "mistral", "prompt": query},
            timeout=30.0
        )
        
        if response.status_code != 200:
            return {"error": "Failed to generate embedding"}
        
        query_embedding = response.json().get("embedding")
        
        # Search
        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=min(n_results, 5)
        )
        
        output = f"🔍 Query: '{query}'\n"
        output += f"📚 Found {len(results['documents'][0])} documents:\n\n"
        
        for i, (doc, distance) in enumerate(zip(results['documents'][0], results['distances'][0])):
            output += f"[{i+1}] (similarity: {1-distance:.2%})\n"
            output += f"{doc[:150]}...\n\n"
        
        return {"content": output, "success": True}
    
    except Exception as e:
        logger.error(f"RAG error: {str(e)}")
        return {"error": f"RAG error: {str(e)}"}

def read_file(filepath: str) -> dict:
    """Read a file safely"""
    try:
        full_path = Path(DATA_DIR) / filepath
        full_path = full_path.resolve()
        allowed_dir = Path(DATA_DIR).resolve()
        
        if not str(full_path).startswith(str(allowed_dir)):
            return {"error": "Security: Access denied"}
        
        if not full_path.exists():
            return {"error": f"File not found: {filepath}"}
        
        with open(full_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return {"content": content, "success": True}
    
    except Exception as e:
        return {"error": f"File read error: {str(e)}"}

def http_get(url: str) -> dict:
    """Make HTTP GET request"""
    try:
        if not url.startswith(("http://", "https://")):
            return {"error": "Invalid URL scheme"}
        
        response = httpx.get(url, timeout=10.0)
        
        return {
            "content": f"Status: {response.status_code}\n\n{response.text[:2000]}",
            "success": True
        }
    
    except Exception as e:
        return {"error": f"HTTP error: {str(e)}"}

def python_run(code: str) -> dict:
    """Execute Python code safely"""
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=10,
            cwd="/app"
        )
        
        output = result.stdout
        if result.stderr:
            output += f"\nERROR:\n{result.stderr}"
        
        return {
            "content": output or "No output",
            "success": result.returncode == 0
        }
    
    except subprocess.TimeoutExpired:
        return {"error": "Execution timeout"}
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

def query_llm(prompt: str, model: str = "mistral") -> dict:
    """Call LLM via LiteLLM"""
    try:
        response = httpx.post(
            f"{LITELLM_BASE_URL}/v1/chat/completions",
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "temperature": 0.7
            },
            timeout=60.0
        )
        
        if response.status_code != 200:
            return {"error": f"LLM error: {response.text}"}
        
        data = response.json()
        result = data.get("choices", [{}])[0].get("message", {}).get("content", "No response")
        
        return {"content": result, "success": True}
    
    except Exception as e:
        return {"error": f"Error: {str(e)}"}

# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/")
async def root():
    return {
        "name": "MCP Agents Server",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/tools")
async def list_tools():
    """List available tools"""
    return {
        "tools": [
            {
                "name": "rag_search",
                "description": "Search in ChromaDB RAG collection",
                "parameters": {
                    "query": "string (required)",
                    "n_results": "integer (optional, default: 3)"
                }
            },
            {
                "name": "read_file",
                "description": "Read a file from data directory",
                "parameters": {
                    "filepath": "string (required, relative path)"
                }
            },
            {
                "name": "http_get",
                "description": "Make HTTP GET request",
                "parameters": {
                    "url": "string (required)"
                }
            },
            {
                "name": "python_run",
                "description": "Execute Python code",
                "parameters": {
                    "code": "string (required)"
                }
            },
            {
                "name": "query_llm",
                "description": "Query LLM via LiteLLM",
                "parameters": {
                    "prompt": "string (required)",
                    "model": "string (optional, default: mistral)"
                }
            }
        ]
    }

@app.post("/tools/call")
async def call_tool(tool: ToolCall):
    """Execute a tool"""
    name = tool.name
    args = tool.arguments
    
    logger.info(f"Calling tool: {name} with args: {args}")
    
    result = None
    
    if name == "rag_search":
        result = rag_search(args.get("query", ""), args.get("n_results", 3))
    elif name == "read_file":
        result = read_file(args.get("filepath", ""))
    elif name == "http_get":
        result = http_get(args.get("url", ""))
    elif name == "python_run":
        result = python_run(args.get("code", ""))
    elif name == "query_llm":
        result = query_llm(args.get("prompt", ""), args.get("model", "mistral"))
    else:
        raise HTTPException(status_code=404, detail=f"Tool not found: {name}")
    
    if "error" in result:
        return {"error": result["error"], "success": False}
    else:
        return {
            "content": result.get("content", ""),
            "success": result.get("success", True)
        }

# ============================================================================
# MCP Protocol Support
# ============================================================================

@app.get("/spec")
async def mcp_spec():
    """MCP Protocol specification"""
    return {
        "protocolVersion": "2024-11-05",
        "capabilities": {
            "tools": {
                "listChanged": False
            }
        },
        "serverInfo": {
            "name": "mcp-agents-server",
            "version": "1.0.0"
        }
    }

@app.post("/message")
async def handle_message(message: dict):
    """Handle MCP messages"""
    method = message.get("method")
    params = message.get("params", {})
    
    if method == "tools/list":
        tools = []
        for tool_info in (await list_tools())["tools"]:
            tools.append({
                "name": tool_info["name"],
                "description": tool_info["description"],
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        k: {"type": "string" if isinstance(v, str) else "integer"}
                        for k, v in tool_info["parameters"].items()
                    }
                }
            })
        return {"result": {"tools": tools}}
    
    elif method == "tools/call":
        result = await call_tool(ToolCall(**params))
        return {"result": result}
    
    else:
        raise HTTPException(status_code=400, detail=f"Unknown method: {method}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)
