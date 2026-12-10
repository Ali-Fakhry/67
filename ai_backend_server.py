import os
from typing import Literal, Optional

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="AI Assistant Backend (Groq & Gemini)", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User prompt or message")
    provider: Literal["auto", "groq", "gemini"] = Field(
        default="auto", description="Target LLM provider"
    )
    model: Optional[str] = Field(
        default=None, description="Optional model override for the selected provider"
    )
    system_prompt: Optional[str] = Field(
        default="You are a helpful, accurate assistant.",
        description="System instruction",
    )
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)


class ChatResponse(BaseModel):
    provider: str
    model: str
    reply: str


async def call_groq(req: ChatRequest) -> ChatResponse:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(status_code=500, detail="GROQ_API_KEY is not configured.")

    model_name = req.model or os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model_name,
        "temperature": req.temperature,
        "messages": [
            {"role": "system", "content": req.system_prompt or "You are a helpful assistant."},
            {"role": "user", "content": req.message},
        ],
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, headers=headers, json=payload)

    if response.status_code >= 400:
        raise HTTPException(
            status_code=response.status_code,
            detail=f"Groq API error: {response.text}",
        )

    data = response.json()
    try:
        reply_text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise HTTPException(status_code=502, detail=f"Unexpected Groq response format: {exc}")

    return ChatResponse(provider="groq", model=model_name, reply=reply_text)


async def call_gemini(req: ChatRequest) -> ChatResponse:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured.")

    model_name = req.model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
    }
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [{"text": req.message}],
            }
        ],
        "generationConfig": {
            "temperature": req.temperature,
        },
    }
    if req.system_prompt:
        payload["systemInstruction"] = {
            "parts": [{"text": req.system_prompt}],
        }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(url, headers=headers, json=payload)

    if response.status_code >= 400:
        raise HTTPException(
            status_code=response.status_code,
            detail=f"Gemini API error: {response.text}",
        )

    data = response.json()
    try:
        parts = data["candidates"][0]["content"]["parts"]
        reply_text = "".join(part.get("text", "") for part in parts if "text" in part)
    except (KeyError, IndexError) as exc:
        raise HTTPException(status_code=502, detail=f"Unexpected Gemini response format: {exc}")

    return ChatResponse(provider="gemini", model=model_name, reply=reply_text)


@app.get("/health")
async def health_check() -> dict:
    return {
        "status": "ok",
        "groq_configured": bool(os.getenv("GROQ_API_KEY", "").strip()),
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY", "").strip()),
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest) -> ChatResponse:
    selected = req.provider
    if selected == "auto":
        if os.getenv("GROQ_API_KEY", "").strip():
            selected = "groq"
        elif os.getenv("GEMINI_API_KEY", "").strip():
            selected = "gemini"
        else:
            raise HTTPException(
                status_code=500,
                detail="No LLM API key configured. Set GROQ_API_KEY or GEMINI_API_KEY.",
            )

    if selected == "groq":
        return await call_groq(req)
    if selected == "gemini":
        return await call_gemini(req)

    raise HTTPException(status_code=400, detail=f"Unsupported provider: {selected}")


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8000"))
    uvicorn.run("ai_backend_server:app", host="0.0.0.0", port=port, reload=False)
