"""Local chat API. Run with: uvicorn backend.main:app --host 127.0.0.1."""
import os
from typing import Literal

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

OLLAMA_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
MODEL = os.getenv("OLLAMA_MODEL", "qwen3.5:0.8b")
app = FastAPI(title="Local Ollama Chat")


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=32000)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=100)
    temperature: float = Field(default=0.7, ge=0, le=2)


class ChatResponse(BaseModel):
    content: str
    model: str


@app.get("/health")
async def health():
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(f"{OLLAMA_URL}/api/tags")
            response.raise_for_status()
            models = [item["name"] for item in response.json().get("models", [])]
        return {"status": "ready" if MODEL in models else "model_missing", "model": MODEL}
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        raise HTTPException(503, "Ollama is unavailable. Start it with `ollama serve`.") from exc


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if request.messages[-1].role != "user":
        raise HTTPException(422, "The last message must be from the user.")
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(300, connect=5)) as client:
            response = await client.post(
                f"{OLLAMA_URL}/api/chat",
                json={
                    "model": MODEL,
                    "messages": [message.model_dump() for message in request.messages],
                    "stream": False,
                    "think": False,
                    "options": {"temperature": request.temperature},
                },
            )
            response.raise_for_status()
            content = response.json()["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("Empty model response")
            return ChatResponse(content=content, model=MODEL)
    except httpx.TimeoutException as exc:
        raise HTTPException(504, "Ollama took too long. Try a shorter message.") from exc
    except httpx.HTTPStatusError as exc:
        detail = (f"Model missing. Run `ollama pull {MODEL}`." if exc.response.status_code == 404
                  else "Ollama could not generate a reply. Check its logs.")
        raise HTTPException(502, detail) from exc
    except httpx.RequestError as exc:
        raise HTTPException(503, "Cannot connect to Ollama. Start it with `ollama serve`.") from exc
    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(502, "Ollama returned an invalid response.") from exc
