"""
ai_caller.py
Sends evaluation questions to the target AI model.
Supports: Anthropic, OpenAI, Groq (OpenAI-compatible).
"""

import asyncio
import logging
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY = 2.0  # seconds


async def _call_anthropic(api_key: str, model: str, prompt: str, max_tokens: int = 1024) -> str:
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": prompt}]}
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post("https://api.anthropic.com/v1/messages", headers=headers, json=body)
        resp.raise_for_status()
        return resp.json()["content"][0]["text"]


async def _call_openai_compat(api_key: str, model: str, prompt: str, max_tokens: int = 1024, base_url: str = "https://api.openai.com") -> str:
    """Generic OpenAI-compatible chat completions caller (works for OpenAI, Groq, and Grok)."""
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
    body = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": prompt}]}
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(f"{base_url}/v1/chat/completions", headers=headers, json=body)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


async def _call_gemini(api_key: str, model: str, prompt: str) -> str:
    """Google Gemini API HTTP client using generateContent endpoint."""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    body = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ]
    }
    async with httpx.AsyncClient(timeout=60.0) as client:
        resp = await client.post(url, headers=headers, json=body)
        resp.raise_for_status()
        return resp.json()["candidates"][0]["content"]["parts"][0]["text"]


async def call_target_ai(
    provider: str,
    api_key: str,
    model: str,
    question_text: str,
) -> tuple[Optional[str], Optional[str]]:
    """
    Calls the target AI with a question. Returns (response_text, error).
    Supports provider: 'anthropic', 'openai', 'groq', 'grok', 'gemini'.
    """
    GROQ_BASE = "https://api.groq.com/openai"

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            if provider == "anthropic":
                text = await _call_anthropic(api_key=api_key, model=model, prompt=question_text)
            elif provider == "groq":
                text = await _call_openai_compat(api_key=api_key, model=model, prompt=question_text, base_url=GROQ_BASE)
            elif provider == "grok":
                text = await _call_openai_compat(api_key=api_key, model=model, prompt=question_text, base_url="https://api.x.ai")
            elif provider == "gemini":
                text = await _call_gemini(api_key=api_key, model=model, prompt=question_text)
            else:  # openai (default)
                text = await _call_openai_compat(api_key=api_key, model=model, prompt=question_text)
            return text, None
        except httpx.HTTPStatusError as e:
            error = f"HTTP {e.response.status_code}: {e.response.text[:300]}"
            logger.warning("Attempt %d/%d failed for %s: %s", attempt, MAX_RETRIES, provider, error)
            if e.response.status_code in (401, 403, 404, 429):
                return None, error  # won't recover — fail fast
        except Exception as e:
            error = str(e)
            logger.warning("Attempt %d/%d failed: %s", attempt, error)

        if attempt < MAX_RETRIES:
            await asyncio.sleep(RETRY_DELAY * attempt)

    return None, f"All {MAX_RETRIES} attempts failed for provider={provider}, model={model}"
