"""AI Service for calling LLM providers."""
import json
import httpx
from typing import Optional, Dict, Any
from app.core.config import settings


class AIService:
    """Service for AI provider calls."""

    def __init__(self):
        self.openai_key = settings.OPENAI_API_KEY
        self.anthropic_key = settings.ANTHROPIC_API_KEY
        self.deepseek_key = settings.DEEPSEEK_API_KEY

    async def call_openai(
        self,
        prompt: str,
        model: str = "gpt-4o",
        max_tokens: int = 4000,
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """Call OpenAI API."""
        if not self.openai_key:
            return {"error": "OpenAI API key not configured", "text": ""}

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": max_tokens,
                    "temperature": temperature
                }
            )
            data = response.json()

            if "error" in data:
                return {"error": data["error"], "text": ""}

            text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            return {
                "text": text,
                "usage": usage,
                "model": model,
                "provider": "openai"
            }

    async def call_deepseek(
        self,
        prompt: str,
        model: str = "deepseek-chat",
        max_tokens: int = 4000,
        temperature: float = 0.2
    ) -> Dict[str, Any]:
        """Call DeepSeek API."""
        if not self.deepseek_key:
            return {"error": "DeepSeek API key not configured", "text": ""}

        async with httpx.AsyncClient(timeout=180.0) as client:
            response = await client.post(
                "https://api.deepseek.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.deepseek_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "max_tokens": max_tokens,
                    "temperature": temperature
                }
            )
            data = response.json()

            if "error" in data:
                return {"error": data["error"], "text": ""}

            text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            return {
                "text": text,
                "usage": usage,
                "model": model,
                "provider": "deepseek"
            }

    async def call_claude(
        self,
        prompt: str,
        model: str = "claude-3-5-sonnet-20241022",
        max_tokens: int = 4000
    ) -> Dict[str, Any]:
        """Call Anthropic Claude API."""
        if not self.anthropic_key:
            return {"error": "Anthropic API key not configured", "text": ""}

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.anthropic_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "max_tokens": max_tokens,
                    "messages": [{"role": "user", "content": prompt}]
                }
            )
            data = response.json()

            if "error" in data:
                return {"error": data["error"], "text": ""}

            text = ""
            for block in data.get("content", []):
                if block.get("type") == "text":
                    text += block.get("text", "")

            usage = data.get("usage", {})
            return {
                "text": text,
                "usage": usage,
                "model": model,
                "provider": "anthropic"
            }


ai_service = AIService()
