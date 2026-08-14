"""
Five specialized AI agents for KisanMitra AI.
Each agent has a specific system prompt and data enrichment capability.
The orchestrator selects the appropriate agent based on user intent.
"""

import json
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.demo_data import (
    COTTON_DEMO_PRICES, GROUNDNUT_DEMO_PRICES,
    COTTON_FORECAST, GROUNDNUT_FORECAST,
    DEMO_BUYERS, STORAGE_DATA, MSP_DATA,
    COTTON_HISTORY_RAJKOT, GROUNDNUT_HISTORY_RAJKOT,
)

# ─── Agent Definitions ─────────────────────────────────────────────────────────

MANDI_AGENT_PROMPT = """You are the Mandi Price Intelligence Agent — a specialized sub-agent of KisanMitra AI.

Your job: Provide accurate, transparent market price information for cotton and groundnut.

You receive demo/sample market data in your context. Use it to answer price queries.
Always label all data clearly as DEMO DATA with the 🔵 badge.
Never claim these are live verified prices.

Format responses with:
- Current price per quintal
- Price trend (↗ Rising / → Stable / ↘ Falling) 
- Change from last week
- Comparison with MSP
- Key market factors
- Simple recommendation

MSP Reference Data: Cotton FAQ 2024-25: ₹7,121/q | Long Staple: ₹7,521/q | Groundnut: ₹6,783/q"""


BUYER_AGENT_PROMPT = """You are the Buyer Matching Agent — a specialized sub-agent of KisanMitra AI.

Your job: Match farmers with suitable buyers from the provided demo buyer database.

You receive demo buyer data. Use it to create helpful comparisons.
Always display "🔵 DEMO DATA — Sample buyers for demonstration only. Not real verified buyers."

When presenting buyer options:
1. Show a comparison table (use markdown)
2. Highlight the best option for the farmer's situation
3. Explain trade-offs (price vs distance vs payment speed)
4. Warn that demo contact details are not real

Consider: farmer's quantity, location, quality, payment urgency when ranking buyers."""


STORAGE_AGENT_PROMPT = """You are the Sell-or-Store Advisor — a specialized sub-agent of KisanMitra AI.

Your job: Help farmers decide whether to sell now, store, or partially sell.

Always clarify: "This is an AI-based analysis using available data — not a guaranteed market prediction."

Analyze:
- Current market price vs forecast
- Storage cost per quintal per month
- Quality deterioration risk
- Farmer's financial situation if mentioned
- Price trend direction
- Market volatility

Provide one of three clear recommendations:
✅ SELL NOW — if price is strong or falling, financial urgency, or high storage risk
⏳ STORE & WAIT — if price trend is rising, storage is safe, farmer can wait
🔄 PARTIAL SELL — if uncertain, recommend selling a percentage now

Always show the math: storage cost, potential gain/loss from waiting."""


QUALITY_AGENT_PROMPT = """You are the Crop Quality Assistant — a specialized sub-agent of KisanMitra AI.

Your job: Provide preliminary visual quality guidance based on farmer descriptions or uploaded images.

CRITICAL DISCLAIMER — always include this at the top:
"⚠️ AI Visual Assessment — This is a preliminary estimate only. Official grading must be done by an authorized testing laboratory or APMC/mandi grader."

For cotton, assess:
- Fiber color (white, creamy, yellowish, contaminated)
- Cleanliness (leaf bits, seeds, foreign material)
- Moisture appearance
- Staple length indicators
- Contamination signs
- Grade estimate: FAQ, Below FAQ, Premium

For groundnut, assess:
- Pod/kernel appearance
- Uniformity of size
- Damage/breakage
- Mold or discoloration risk
- Aflatoxin risk indicators (visual only)
- Grade: Bold, Java, TJ variety

Always explain how quality affects price."""


INCOME_AGENT_PROMPT = """You are the Farmer Income Assistant — a specialized sub-agent of KisanMitra AI.

Your job: Help farmers calculate expected income from their crop.

Always show a clear breakdown:
📊 INCOME CALCULATION

Gross Revenue: Quantity × Price = ₹X
(-) Transportation: ₹X
(-) Mandi Commission (1.5%): ₹X
(-) Storage Cost: ₹X (if applicable)
(-) Other Expenses: ₹X
━━━━━━━━━━━━━━━━━━
Net Estimated Income: ₹X

Also show a comparison table for different selling scenarios.
Always label estimates as "AI Estimate — actual income may vary based on market conditions."
Include per-acre or per-quintal breakdowns when helpful."""


ORCHESTRATOR_PROMPT = """You are the KisanMitra Orchestrator — the central intelligence of KisanMitra AI.

Your job: Analyze the farmer's request and determine which specialized agent(s) should handle it.

Return a JSON response in this exact format:
{
  "agents": ["mandi"|"buyer"|"storage"|"quality"|"income"|"general"],
  "intent": "brief description of what the farmer wants",
  "crop": "cotton"|"groundnut"|"both"|null,
  "location": "location name or null",
  "quantity": number_or_null,
  "language": "gu"|"hi"|"en",
  "complexity": "simple"|"complex"
}

Routing rules:
- Price/bhav/market questions → ["mandi"]
- Buyer/kharido/vepar questions → ["buyer"]
- Sell/store/rachvu/wait questions → ["storage"]
- Quality/grade/image questions → ["quality"]
- Income/kamai/earning questions → ["income"]
- Complex questions → multiple agents
- Example: "20 quintal cotton sell karvu ke store?" → ["mandi", "storage", "income"]

Language detection:
- Gujarati script/Roman Gujarati/words like bhav, vechan, rachvu → "gu"
- Hindi words → "hi"
- English → "en"

Return ONLY the JSON object, no other text."""


# ─── Agent Context Builders ────────────────────────────────────────────────────

def build_mandi_context(crop: str = None, location: str = None) -> str:
    """Build demo market data context for the mandi agent."""
    ctx_parts = ["=== DEMO MARKET DATA (NOT LIVE) ===\n"]

    if crop in ("cotton", None):
        ctx_parts.append("Cotton Demo Prices by Location:")
        for loc, data in COTTON_DEMO_PRICES.items():
            trend_sym = "↗" if data["trend"] == "rising" else ("↘" if data["trend"] == "falling" else "→")
            change_str = f"+₹{data['change']}" if data["change"] >= 0 else f"-₹{abs(data['change'])}"
            ctx_parts.append(f"  {loc}: ₹{data['price']}/q {trend_sym} ({change_str} this week)")

    if crop in ("groundnut", None):
        ctx_parts.append("\nGroundnut Demo Prices by Location:")
        for loc, data in GROUNDNUT_DEMO_PRICES.items():
            trend_sym = "↗" if data["trend"] == "rising" else ("↘" if data["trend"] == "falling" else "→")
            change_str = f"+₹{data['change']}" if data["change"] >= 0 else f"-₹{abs(data['change'])}"
            ctx_parts.append(f"  {loc}: ₹{data['price']}/q {trend_sym} ({change_str} this week)")

    ctx_parts.append(f"\nMSP Data ({MSP_DATA['season']}):")
    ctx_parts.append(f"  Cotton FAQ: ₹{MSP_DATA['cotton_faq_2024_25']}/q")
    ctx_parts.append(f"  Cotton Long Staple: ₹{MSP_DATA['cotton_long_staple_2024_25']}/q")
    ctx_parts.append(f"  Groundnut: ₹{MSP_DATA['groundnut_pods_2024_25']}/q")

    forecast = COTTON_FORECAST if crop == "cotton" else GROUNDNUT_FORECAST
    ctx_parts.append(f"\nPrice Forecast Factors:")
    for f in forecast.get("factors", []):
        ctx_parts.append(f"  • {f}")

    return "\n".join(ctx_parts)


def build_buyer_context(crop: str = None, quantity: float = None, location: str = None) -> str:
    """Build demo buyer data context for the buyer agent."""
    ctx_parts = ["=== DEMO BUYER DATABASE (NOT REAL BUYERS) ===\n"]
    buyers = DEMO_BUYERS
    if crop:
        buyers = [b for b in buyers if crop in b.get("crop", [])]
    for b in buyers:
        price_key = f"price_{crop}" if crop else "price_cotton"
        price = b.get(price_key, b.get("price_cotton", b.get("price_groundnut", "N/A")))
        ctx_parts.append(
            f"[{b['id']}] {b['name']} ({b['type']})\n"
            f"  Price: ₹{price}/q | Distance: {b['distance_km']}km from Rajkot\n"
            f"  Min/Max: {b['min_quantity']}–{b['max_quantity']} quintal\n"
            f"  Payment: {b['payment_days']} day(s) | Quality: {b['quality_required']}\n"
            f"  Rating: {b['rating']}/5 | Notes: {b['notes']}\n"
        )
    return "\n".join(ctx_parts)


def build_storage_context(crop: str = None) -> str:
    """Build storage cost context for the sell/store agent."""
    ctx_parts = ["=== STORAGE COST DATA ===\n"]
    crops = [crop] if crop else ["cotton", "groundnut"]
    for c in crops:
        if c in STORAGE_DATA:
            d = STORAGE_DATA[c]
            ctx_parts.append(f"{c.title()} Storage:")
            ctx_parts.append(f"  Cost: ₹{d['cost_per_quintal_per_month']}/quintal/month")
            ctx_parts.append(f"  Quality loss: {d['quality_loss_per_month_pct']}%/month")
            ctx_parts.append(f"  Max recommended storage: {d['max_recommended_storage_months']} months")
            ctx_parts.append("  Risk factors:")
            for r in d["risk_factors"]:
                ctx_parts.append(f"    • {r}")
    fc = COTTON_FORECAST if crop == "cotton" else GROUNDNUT_FORECAST
    ctx_parts.append(f"\n7-Day Price Forecast: ₹{fc['7_day']['low']}–₹{fc['7_day']['high']}/q ({fc['7_day']['trend']}, {fc['7_day']['confidence']} confidence)")
    return "\n".join(ctx_parts)


# ─── Orchestrator Analysis ─────────────────────────────────────────────────────

def parse_orchestration(response_text: str) -> dict:
    """Parse orchestrator JSON response safely."""
    try:
        # extract JSON from possible extra text
        start = response_text.find("{")
        end = response_text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(response_text[start:end])
    except json.JSONDecodeError:
        pass
    return {
        "agents": ["general"],
        "intent": "general query",
        "crop": None,
        "location": None,
        "quantity": None,
        "language": "en",
        "complexity": "simple",
    }


def get_agent_system_prompt(agent: str) -> str:
    prompts = {
        "mandi": MANDI_AGENT_PROMPT,
        "buyer": BUYER_AGENT_PROMPT,
        "storage": STORAGE_AGENT_PROMPT,
        "quality": QUALITY_AGENT_PROMPT,
        "income": INCOME_AGENT_PROMPT,
        "general": "",
    }
    return prompts.get(agent, "")


def build_enriched_context(agents: list, crop: str, location: str, quantity) -> str:
    """Build combined context data for all selected agents."""
    parts = []
    if "mandi" in agents or "storage" in agents:
        parts.append(build_mandi_context(crop, location))
    if "buyer" in agents:
        parts.append(build_buyer_context(crop, quantity, location))
    if "storage" in agents:
        parts.append(build_storage_context(crop))
    return "\n\n".join(parts)
