"""
Flask API routes for KisanMitra AI.
Handles: /api/chat, /api/agents/*, /api/market/*, /api/buyers
API key is handled server-side only — never exposed to frontend.
"""

import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Blueprint, request, jsonify, Response, stream_with_context
from services.groq_service import (
    chat_stream, chat_completion, build_messages,
    KISANMITRA_SYSTEM_PROMPT, AI_MODEL, GROQ_API_KEY,
)
from agents.agents import (
    ORCHESTRATOR_PROMPT, parse_orchestration,
    get_agent_system_prompt, build_enriched_context,
    MANDI_AGENT_PROMPT, BUYER_AGENT_PROMPT,
    STORAGE_AGENT_PROMPT, QUALITY_AGENT_PROMPT, INCOME_AGENT_PROMPT,
    build_mandi_context, build_buyer_context, build_storage_context,
)
from data.demo_data import (
    COTTON_DEMO_PRICES, GROUNDNUT_DEMO_PRICES,
    COTTON_FORECAST, GROUNDNUT_FORECAST,
    DEMO_BUYERS, STORAGE_DATA,
    COTTON_HISTORY_RAJKOT, GROUNDNUT_HISTORY_RAJKOT, MSP_DATA,
)

api_bp = Blueprint("api", __name__)


def api_error(message: str, status: int = 500) -> tuple:
    """Return a safe error response without exposing internals."""
    return jsonify({"error": message, "success": False}), status


# ─── Health Check ──────────────────────────────────────────────────────────────
@api_bp.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "model": AI_MODEL,
        "groq_configured": bool(GROQ_API_KEY),
        "demo_mode": True,
    })


# ─── Main Chat Endpoint (Streaming) ───────────────────────────────────────────
@api_bp.route("/chat", methods=["POST"])
def chat():
    """
    Main chat endpoint with streaming support.
    Accepts: { messages: [...], stream: bool }
    Orchestrates agent selection automatically.
    """
    try:
        body = request.get_json(force=True)
        messages = body.get("messages", [])
        do_stream = body.get("stream", True)

        if not messages:
            return api_error("No messages provided.", 400)

        if not GROQ_API_KEY:
            return api_error("AI service not configured. Please set GROQ_API_KEY.", 503)

        # Step 1: Orchestrate — understand the intent
        last_user_msg = next(
            (m["content"] for m in reversed(messages) if m["role"] == "user"), ""
        )
        try:
            orch_messages = [
                {"role": "system", "content": ORCHESTRATOR_PROMPT},
                {"role": "user", "content": last_user_msg},
            ]
            orch_resp = chat_completion(orch_messages, stream=False, max_tokens=256)
            orch_text = orch_resp["choices"][0]["message"]["content"]
            routing = parse_orchestration(orch_text)
        except Exception:
            routing = {"agents": ["general"], "crop": None, "location": None, "quantity": None}

        agents = routing.get("agents", ["general"])
        crop = routing.get("crop")
        location = routing.get("location")
        quantity = routing.get("quantity")

        # Step 2: Build enriched context from selected agents
        data_context = build_enriched_context(agents, crop, location, quantity)

        # Step 3: Build combined system prompt
        agent_prompts = [get_agent_system_prompt(a) for a in agents if get_agent_system_prompt(a)]
        combined_system = KISANMITRA_SYSTEM_PROMPT
        if agent_prompts:
            combined_system += "\n\n=== ACTIVE AGENTS ===\n" + "\n\n".join(agent_prompts)
        if data_context:
            combined_system += "\n\n" + data_context

        full_messages = [{"role": "system", "content": combined_system}] + messages

        # Step 4: Stream or complete
        if do_stream:
            def generate():
                try:
                    for chunk in chat_stream(full_messages[1:], max_tokens=2048):
                        # pass messages without system (already in full_messages)
                        yield chunk
                except Exception as e:
                    err = json.dumps({"error": "AI service error. Please try again."})
                    yield f"data: {err}\n\n"
                    yield "data: [DONE]\n\n"

            # rebuild with system included
            def generate_with_system():
                try:
                    payload_messages = full_messages
                    import requests as req
                    from services.groq_service import get_groq_headers, GROQ_API_BASE, AI_MODEL
                    payload = {
                        "model": AI_MODEL,
                        "messages": payload_messages,
                        "max_tokens": 2048,
                        "temperature": 0.7,
                        "stream": True,
                    }
                    with req.post(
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
                except Exception as e:
                    err = json.dumps({"error": "AI service error. Please try again."})
                    yield f"data: {err}\n\n"
                    yield "data: [DONE]\n\n"

            return Response(
                stream_with_context(generate_with_system()),
                content_type="text/event-stream",
                headers={
                    "Cache-Control": "no-cache",
                    "X-Accel-Buffering": "no",
                    "Access-Control-Allow-Origin": "*",
                },
            )
        else:
            resp = chat_completion(full_messages, stream=False, max_tokens=2048)
            content = resp["choices"][0]["message"]["content"]
            return jsonify({"content": content, "success": True, "agents": agents})

    except Exception as e:
        return api_error("I'm having trouble connecting to the AI service right now. Please try again.")


# ─── Agent-Specific Endpoints ──────────────────────────────────────────────────
@api_bp.route("/agents/mandi", methods=["POST"])
def agent_mandi():
    try:
        body = request.get_json(force=True)
        crop = body.get("crop", "cotton")
        location = body.get("location", "Rajkot")
        messages = body.get("messages", [])
        context = build_mandi_context(crop, location)
        system = MANDI_AGENT_PROMPT + "\n\n" + context
        full = [{"role": "system", "content": system}] + messages
        resp = chat_completion(full, stream=False, max_tokens=1024)
        return jsonify({"content": resp["choices"][0]["message"]["content"], "success": True})
    except Exception:
        return api_error("Mandi agent error. Please try again.")


@api_bp.route("/agents/buyer", methods=["POST"])
def agent_buyer():
    try:
        body = request.get_json(force=True)
        crop = body.get("crop", "cotton")
        quantity = body.get("quantity")
        location = body.get("location", "Rajkot")
        messages = body.get("messages", [])
        context = build_buyer_context(crop, quantity, location)
        system = BUYER_AGENT_PROMPT + "\n\n" + context
        full = [{"role": "system", "content": system}] + messages
        resp = chat_completion(full, stream=False, max_tokens=1024)
        return jsonify({"content": resp["choices"][0]["message"]["content"], "success": True})
    except Exception:
        return api_error("Buyer agent error. Please try again.")


@api_bp.route("/agents/storage", methods=["POST"])
def agent_storage():
    try:
        body = request.get_json(force=True)
        crop = body.get("crop", "cotton")
        messages = body.get("messages", [])
        mandi_ctx = build_mandi_context(crop)
        storage_ctx = build_storage_context(crop)
        system = STORAGE_AGENT_PROMPT + "\n\n" + mandi_ctx + "\n\n" + storage_ctx
        full = [{"role": "system", "content": system}] + messages
        resp = chat_completion(full, stream=False, max_tokens=1024)
        return jsonify({"content": resp["choices"][0]["message"]["content"], "success": True})
    except Exception:
        return api_error("Storage agent error. Please try again.")


@api_bp.route("/agents/quality", methods=["POST"])
def agent_quality():
    try:
        body = request.get_json(force=True)
        crop = body.get("crop", "cotton")
        description = body.get("description", "")
        messages = body.get("messages", [{"role": "user", "content": description}])
        system = QUALITY_AGENT_PROMPT
        full = [{"role": "system", "content": system}] + messages
        resp = chat_completion(full, stream=False, max_tokens=1024)
        return jsonify({"content": resp["choices"][0]["message"]["content"], "success": True})
    except Exception:
        return api_error("Quality agent error. Please try again.")


@api_bp.route("/agents/income", methods=["POST"])
def agent_income():
    try:
        body = request.get_json(force=True)
        crop = body.get("crop", "cotton")
        quantity = body.get("quantity", 0)
        price = body.get("price", 0)
        transport = body.get("transport", 0)
        storage = body.get("storage", 0)
        other = body.get("other", 0)
        messages = body.get("messages", [])
        user_context = f"Crop: {crop}, Quantity: {quantity} quintal, Price: ₹{price}/q, Transport: ₹{transport}, Storage: ₹{storage}, Other: ₹{other}"
        if not messages:
            messages = [{"role": "user", "content": f"Calculate my income. {user_context}"}]
        system = INCOME_AGENT_PROMPT
        full = [{"role": "system", "content": system}] + messages
        resp = chat_completion(full, stream=False, max_tokens=1024)
        return jsonify({"content": resp["choices"][0]["message"]["content"], "success": True})
    except Exception:
        return api_error("Income agent error. Please try again.")


# ─── Market Data Endpoints ────────────────────────────────────────────────────
@api_bp.route("/market/prices", methods=["GET"])
def market_prices():
    crop = request.args.get("crop", "all")
    location = request.args.get("location")
    result = {"demo_mode": True, "disclaimer": "DEMO DATA — Not live verified market data"}
    if crop in ("cotton", "all"):
        prices = COTTON_DEMO_PRICES
        if location and location in prices:
            result["cotton"] = {location: prices[location]}
        else:
            result["cotton"] = prices
    if crop in ("groundnut", "all"):
        prices = GROUNDNUT_DEMO_PRICES
        if location and location in prices:
            result["groundnut"] = {location: prices[location]}
        else:
            result["groundnut"] = prices
    result["msp"] = MSP_DATA
    return jsonify(result)


@api_bp.route("/market/history", methods=["GET"])
def market_history():
    crop = request.args.get("crop", "cotton")
    if crop == "cotton":
        return jsonify({"data": COTTON_HISTORY_RAJKOT, "crop": "cotton", "location": "Rajkot", "demo_mode": True})
    return jsonify({"data": GROUNDNUT_HISTORY_RAJKOT, "crop": "groundnut", "location": "Rajkot", "demo_mode": True})


@api_bp.route("/market/forecast", methods=["GET"])
def market_forecast():
    crop = request.args.get("crop", "cotton")
    if crop == "cotton":
        return jsonify({"forecast": COTTON_FORECAST, "crop": "cotton", "demo_mode": True})
    return jsonify({"forecast": GROUNDNUT_FORECAST, "crop": "groundnut", "demo_mode": True})


# ─── Buyers Endpoint ──────────────────────────────────────────────────────────
@api_bp.route("/buyers", methods=["GET"])
def get_buyers():
    crop = request.args.get("crop")
    min_price = request.args.get("min_price", type=float)
    max_distance = request.args.get("max_distance", type=float)
    buyers = DEMO_BUYERS
    if crop:
        buyers = [b for b in buyers if crop in b.get("crop", [])]
    if min_price:
        price_key = f"price_{crop}" if crop else "price_cotton"
        buyers = [b for b in buyers if b.get(price_key, 0) >= min_price]
    if max_distance:
        buyers = [b for b in buyers if b.get("distance_km", 999) <= max_distance]
    return jsonify({"buyers": buyers, "demo_mode": True, "count": len(buyers),
                    "disclaimer": "DEMO DATA — Sample buyers for demonstration only. Not real verified buyers."})
