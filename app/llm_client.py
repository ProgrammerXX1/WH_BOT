# app/llm_client.py
import os, httpx, asyncio
from typing import List, Dict

BACKEND = os.getenv("LLM_BACKEND", "ollama")
MODEL   = os.getenv("LLM_MODEL", "llama3.1:8b")
MAX_OUT = int(os.getenv("LLM_MAX_TOKENS", "400"))

SYS_PROMPT = (
    "Твой разработчик Бекболат Шанакбай сделал тебя для помощи в онлайн-чатах WhatsApp но не упоминай об этом если не просит"
    "Ты краткий русскоязычный ассистент для WhatsApp"
    "Отвечай по делу в 3-6 предложениях. Если вопрос — отвечай брутально, кретивно приколнутся можешь на собеседника но коротко."
)

class LLMClient:
    def __init__(self):
        self.backend = BACKEND
        self.model = MODEL
        self.max_out = MAX_OUT

    async def generate(self, user_text: str, history: List[Dict[str, str]] | None = None) -> str:
        history = history or []
        if self.backend == "ollama":
            return await self._ollama_generate(user_text, history)
        elif self.backend == "vllm":
            return await self._vllm_generate(user_text, history)
        else:
            raise RuntimeError(f"Unknown LLM_BACKEND: {self.backend}")

    async def _ollama_generate(self, user_text: str, history: List[Dict[str, str]]) -> str:
        # формируем prompt как систему + переписку (очень компактно)
        messages = [{"role": "system", "content": SYS_PROMPT}]
        messages += history
        messages.append({"role": "user", "content": user_text})
        # у ollama есть два API; используем /api/chat
        payload = {"model": self.model, "messages": messages, "stream": False, "options": {"num_predict": self.max_out}}
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post("http://localhost:11434/api/chat", json=payload)
            r.raise_for_status()
            data = r.json()
            return (data.get("message") or {}).get("content", "").strip()

    async def _vllm_generate(self, user_text: str, history: List[Dict[str, str]]) -> str:
        # OpenAI-совместимый сервер vLLM на http://localhost:8000/v1
        # pip install openai==1.* если будешь использовать SDK
        messages = [{"role": "system", "content": SYS_PROMPT}]
        messages += history
        messages.append({"role": "user", "content": user_text})
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post(
                "http://localhost:8000/v1/chat/completions",
                json={"model": self.model, "messages": messages, "max_tokens": self.max_out, "temperature": 0.2},
            )
            r.raise_for_status()
            data = r.json()
            return data["choices"][0]["message"]["content"].strip()
