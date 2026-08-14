"""
Demo data for KisanMitra AI — clearly labeled as DEMO DATA.
This file contains sample data for cotton and groundnut markets in Gujarat.
Never present this data as live/verified market information.
"""

from datetime import datetime, timedelta
import random

DEMO_MODE = True

# ─── Cotton Prices ────────────────────────────────────────────────────────────
COTTON_DEMO_PRICES = {
    "Rajkot": {"price": 7250, "unit": "quintal", "trend": "rising", "change": +120},
    "Ahmedabad": {"price": 7180, "unit": "quintal", "trend": "stable", "change": +30},
    "Surat": {"price": 7100, "unit": "quintal", "trend": "falling", "change": -50},
    "Vadodara": {"price": 7200, "unit": "quintal", "trend": "stable", "change": +20},
    "Junagadh": {"price": 7300, "unit": "quintal", "trend": "rising", "change": +150},
    "Bhavnagar": {"price": 7160, "unit": "quintal", "trend": "stable", "change": +10},
    "Amreli": {"price": 7280, "unit": "quintal", "trend": "rising", "change": +100},
    "Surendranagar": {"price": 7220, "unit": "quintal", "trend": "stable", "change": +45},
    "Botad": {"price": 7270, "unit": "quintal", "trend": "rising", "change": +110},
    "Morbi": {"price": 7190, "unit": "quintal", "trend": "stable", "change": +25},
}

# ─── Groundnut Prices ─────────────────────────────────────────────────────────
GROUNDNUT_DEMO_PRICES = {
    "Rajkot": {"price": 6500, "unit": "quintal", "trend": "rising", "change": +200},
    "Ahmedabad": {"price": 6420, "unit": "quintal", "trend": "stable", "change": +50},
    "Junagadh": {"price": 6600, "unit": "quintal", "trend": "rising", "change": +250},
    "Amreli": {"price": 6550, "unit": "quintal", "trend": "rising", "change": +180},
    "Bhavnagar": {"price": 6480, "unit": "quintal", "trend": "stable", "change": +30},
    "Gondal": {"price": 6620, "unit": "quintal", "trend": "rising", "change": +280},
    "Jetpur": {"price": 6540, "unit": "quintal", "trend": "stable", "change": +90},
    "Upleta": {"price": 6580, "unit": "quintal", "trend": "rising", "change": +210},
    "Dhoraji": {"price": 6510, "unit": "quintal", "trend": "stable", "change": +60},
    "Mangrol": {"price": 6490, "unit": "quintal", "trend": "falling", "change": -40},
}

# ─── Historical Price Data (last 30 days) ─────────────────────────────────────
def generate_historical_prices(base_price: float, days: int = 30, volatility: float = 0.02):
    """Generate realistic-looking historical price data for demo purposes."""
    prices = []
    price = base_price * 0.92  # start ~8% lower
    for i in range(days):
        date = (datetime.now() - timedelta(days=days - i)).strftime("%Y-%m-%d")
        change = random.gauss(0.003, volatility)
        price = price * (1 + change)
        prices.append({"date": date, "price": round(price, 0)})
    return prices

COTTON_HISTORY_RAJKOT = generate_historical_prices(7250, 30)
GROUNDNUT_HISTORY_RAJKOT = generate_historical_prices(6500, 30)

# ─── Price Forecast ────────────────────────────────────────────────────────────
COTTON_FORECAST = {
    "7_day": {"low": 7300, "high": 7450, "trend": "moderately_positive", "confidence": "medium"},
    "14_day": {"low": 7350, "high": 7600, "trend": "positive", "confidence": "low"},
    "30_day": {"low": 7200, "high": 7700, "trend": "uncertain", "confidence": "very_low"},
    "factors": [
        "Post-monsoon harvest pressure expected to ease by mid-season",
        "Export demand from Bangladesh and Vietnam remains strong",
        "Gujarat arrivals are 12% lower than last year same period",
        "MSP support floor remains at ₹6,620 for Fair Average Quality (FAQ)",
        "Festival season demand may push prices slightly higher",
    ]
}

GROUNDNUT_FORECAST = {
    "7_day": {"low": 6550, "high": 6700, "trend": "positive", "confidence": "medium"},
    "14_day": {"low": 6600, "high": 6800, "trend": "moderately_positive", "confidence": "low"},
    "30_day": {"low": 6400, "high": 6900, "trend": "uncertain", "confidence": "very_low"},
    "factors": [
        "Oil mill demand remains steady across Saurashtra region",
        "Edible oil import prices affecting domestic groundnut oil demand",
        "Kharif season arrivals expected to increase in 4–6 weeks",
        "Government procurement at MSP ₹6,377 provides price floor",
        "Export to China and Southeast Asia showing improvement",
    ]
}

# ─── Demo Buyers ──────────────────────────────────────────────────────────────
DEMO_BUYERS = [
    {
        "id": "B001",
        "name": "Rajkot Agro Industries",
        "type": "Ginning Mill",
        "crop": ["cotton"],
        "price_cotton": 7400,
        "min_quantity": 20,
        "max_quantity": 500,
        "location": "Rajkot",
        "distance_km": 18,
        "payment_days": 2,
        "quality_required": "FAQ or above",
        "contact_demo": "demo-contact@example.com",
        "rating": 4.5,
        "verified": True,
        "notes": "Prefers clean cotton with moisture < 8%",
    },
    {
        "id": "B002",
        "name": "Saurashtra Cotton Co.",
        "type": "Trader",
        "crop": ["cotton"],
        "price_cotton": 7250,
        "min_quantity": 10,
        "max_quantity": 50,
        "location": "Rajkot",
        "distance_km": 8,
        "payment_days": 0,
        "quality_required": "Any grade",
        "contact_demo": "demo-contact@example.com",
        "rating": 4.0,
        "verified": True,
        "notes": "Same-day payment, accepts lower grades at adjusted price",
    },
    {
        "id": "B003",
        "name": "Gujarat Fibers Pvt. Ltd.",
        "type": "Spinning Mill",
        "crop": ["cotton"],
        "price_cotton": 7500,
        "min_quantity": 100,
        "max_quantity": 2000,
        "location": "Ahmedabad",
        "distance_km": 65,
        "payment_days": 7,
        "quality_required": "Premium (Shankar-6)",
        "contact_demo": "demo-contact@example.com",
        "rating": 4.8,
        "verified": True,
        "notes": "Highest price but requires minimum 100 quintal and premium quality",
    },
    {
        "id": "B004",
        "name": "Gondal Groundnut Processors",
        "type": "Oil Mill",
        "crop": ["groundnut"],
        "price_groundnut": 6650,
        "min_quantity": 20,
        "max_quantity": 300,
        "location": "Gondal",
        "distance_km": 25,
        "payment_days": 3,
        "quality_required": "Bold or Java variety",
        "contact_demo": "demo-contact@example.com",
        "rating": 4.3,
        "verified": True,
        "notes": "Specializes in edible oil extraction, prefers uniformly sized pods",
    },
    {
        "id": "B005",
        "name": "Junagadh Groundnut Exports",
        "type": "Exporter",
        "crop": ["groundnut"],
        "price_groundnut": 6800,
        "min_quantity": 50,
        "max_quantity": 1000,
        "location": "Junagadh",
        "distance_km": 95,
        "payment_days": 10,
        "quality_required": "Export grade, aflatoxin tested",
        "contact_demo": "demo-contact@example.com",
        "rating": 4.6,
        "verified": True,
        "notes": "Export to China/Vietnam — highest price but requires quality certification",
    },
    {
        "id": "B006",
        "name": "Local Mandi Broker - Rajkot",
        "type": "Commission Agent",
        "crop": ["cotton", "groundnut"],
        "price_cotton": 7200,
        "price_groundnut": 6490,
        "min_quantity": 1,
        "max_quantity": 999,
        "location": "Rajkot APMC",
        "distance_km": 5,
        "payment_days": 1,
        "quality_required": "All grades",
        "contact_demo": "demo-contact@example.com",
        "rating": 3.8,
        "verified": False,
        "notes": "Standard mandi channel — charges 1.5% commission",
    },
    {
        "id": "B007",
        "name": "Amreli Cotton Gin",
        "type": "Ginning Mill",
        "crop": ["cotton"],
        "price_cotton": 7350,
        "min_quantity": 15,
        "max_quantity": 200,
        "location": "Amreli",
        "distance_km": 110,
        "payment_days": 3,
        "quality_required": "FAQ",
        "contact_demo": "demo-contact@example.com",
        "rating": 4.2,
        "verified": True,
        "notes": "Good price, further distance — weigh transport cost",
    },
]

# ─── Storage Cost Data ─────────────────────────────────────────────────────────
STORAGE_DATA = {
    "cotton": {
        "cost_per_quintal_per_month": 45,
        "quality_loss_per_month_pct": 0.5,
        "max_recommended_storage_months": 4,
        "risk_factors": [
            "Moisture absorption if not stored in waterproof bags",
            "Pest damage (cotton boll weevil) without fumigation",
            "Fire risk — cotton is highly flammable",
            "Grade downgrade if exposed to humidity",
        ]
    },
    "groundnut": {
        "cost_per_quintal_per_month": 55,
        "quality_loss_per_month_pct": 1.2,
        "max_recommended_storage_months": 3,
        "risk_factors": [
            "Aflatoxin contamination in high humidity",
            "Rancidity development in shelled groundnut",
            "Moisture must stay below 9%",
            "Rodent damage if storage not sealed",
        ]
    }
}

# ─── Demo Farmer Profile ───────────────────────────────────────────────────────
DEMO_FARMER_PROFILE = {
    "name": "Rameshbhai Patel",
    "village": "Jasdan",
    "district": "Rajkot",
    "state": "Gujarat",
    "language": "gu",
    "crops": ["cotton", "groundnut"],
    "cotton_acres": 5.0,
    "groundnut_acres": 3.0,
    "cotton_quantity_quintal": 35,
    "groundnut_quantity_quintal": 20,
    "preferred_market_radius_km": 50,
}

# ─── MSP Data ──────────────────────────────────────────────────────────────────
MSP_DATA = {
    "cotton_faq_2024_25": 7121,
    "cotton_long_staple_2024_25": 7521,
    "groundnut_pods_2024_25": 6783,
    "source": "Government of India - Cabinet Committee on Economic Affairs (CCEA)",
    "season": "Kharif 2024-25",
    "note": "MSP is the Minimum Support Price. Actual mandi prices may vary.",
}
