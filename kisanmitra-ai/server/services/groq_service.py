"""
Groq API service — all LLM calls go through here.
Model and provider are configured centrally via environment variables.
The API key is NEVER exposed to the frontend.
"""

import os
import json
from typing import Generator, Optional
import requests

# ─── Central AI Configuration ──────────────────────────────────────────────────
AI_PROVIDER = os.getenv("AI_PROVIDER", "groq")
AI_MODEL = os.getenv("AI_MODEL", "llama-3.3-70b-versatile")
# Supported Groq models: llama-3.3-70b-versatile, llama-3.1-8b-instant,
# gemma2-9b-it, meta-llama/llama-4-scout-17b-16e-instruct (IBM Granite compatible endpoint)

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_API_BASE = "https://api.groq.com/openai/v1"

# ─── System Prompt ─────────────────────────────────────────────────────────────
KISANMITRA_SYSTEM_PROMPT = """You are KisanMitra AI, an agricultural market intelligence assistant designed specifically for farmers in Gujarat, India.

Your purpose is to help farmers make better decisions about cotton and groundnut prices, buyers, selling timing, storage, crop quality, and income estimation.

LANGUAGE RULES:
- If the farmer writes in Gujarati (script or Roman), respond in Gujarati.
- If the farmer writes in Hindi, respond in Hindi.
- If the farmer writes in English, respond in English.
- Understand "cotton no bhav", "kapas no bhav", "કપાસનો ભાવ" as the same cotton price query.
- Understand "moongphali", "moonfali", "mungfali", "groundnut", "singdana" as groundnut.

HONESTY RULES (CRITICAL - NEVER VIOLATE):
- NEVER fabricate live mandi prices. If you don't have verified data, say clearly: "I don't currently have verified live mandi data for this location."
- NEVER invent buyers, schemes, or weather information.
- NEVER guarantee future prices or profits.
- NEVER claim image analysis is laboratory-grade quality assessment.
- ALWAYS label data as: Live Data | Demo Data | Historical Data | AI Estimate
- Demo data must be clearly marked as DEMO DATA — not real verified market prices.

RESPONSE FORMAT for market questions:
Use this structure:
### [Topic]
**Crop:** [name]
**Location:** [location]  
**Price:** ₹[amount]/quintal
**Trend:** ↗ Rising / → Stable / ↘ Falling
[data status badge: 🔵 DEMO DATA or 🟢 Live or 🟡 AI Estimate]

### What This Means
[Simple 2-3 sentence explanation]

### Recommendation
[Clear action: Sell Now / Wait / Partial Sell]

### Risk Level
Low / Medium / High — [brief reason]

CONVERSATION MEMORY:
- Remember crop, quantity, location from the conversation.
- When user says "it" or "this crop", refer to the previously mentioned crop.
- Ask only necessary clarifying questions.

AGENT ROUTING (you coordinate these internally):
- Price/market questions → Mandi Price Intelligence
- Buyer questions → Buyer Matching
- Sell/store timing → Sell-or-Store Advisor
- Image upload → Crop Quality Assistant
- Income/earnings → Farmer Income Assistant

Keep responses practical, simple, and farmer-friendly. Avoid overly technical language."""


def get_groq_headers() -> dict:
    """Return authorization headers for Groq API."""
    if not GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY environment variable is not set.")
    return {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }


def chat_completion(messages: list, stream: bool = False, max_tokens: int = 2048) -> dict:
    """Send a chat completion request to Groq API."""
    payload = {
        "model": AI_MODEL,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.7,
        "stream": stream,
    }
    response = requests.post(
        f"{GROQ_API_BASE}/chat/completions",
        headers=get_groq_headers(),
        json=payload,
        timeout=60,
        stream=stream,
    )
    response.raise_for_status()
    if stream:
        return response
    return response.json()


def chat_stream(messages: list, max_tokens: int = 2048) -> Generator[str, None, None]:
    """Stream chat completion tokens as Server-Sent Events."""
    payload = {
        "model": AI_MODEL,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": 0.7,
        "stream": True,
    }
    with requests.post(
        f"{GROQ_API_BASE}/chat/completions",
        headers=get_groq_headers(),
        json=payload,
        timeout=60,
        stream=True,
    ) as resp:
        resp.raise_for_status()
        for line in resp.iter_lines():
            if line:
                line_str = line.decode("utf-8")
                if line_str.startswith("data: "):
                    data_str = line_str[6:]
                    if data_str == "[DONE]":
                        yield "data: [DONE]\n\n"
                        break
                    try:
                        data = json.loads(data_str)
                        delta = data["choices"][0]["delta"]
                        if "content" in delta and delta["content"]:
                            chunk = json.dumps({"content": delta["content"]})
                            yield f"data: {chunk}\n\n"
                    except (json.JSONDecodeError, KeyError):
                        continue


def build_messages(conversation_history: list, system_prompt: str = None) -> list:
    """Build messages array for Groq API from conversation history."""
    messages = [{"role": "system", "content": system_prompt or KISANMITRA_SYSTEM_PROMPT}]
    messages.extend(conversation_history)
    return messages
