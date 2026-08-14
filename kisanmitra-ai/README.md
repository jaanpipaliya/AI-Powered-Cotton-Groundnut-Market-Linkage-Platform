# 🌾 KisanMitra AI
## Cotton & Groundnut Market Intelligence Assistant for Gujarat Farmers

[![Demo Data](https://img.shields.io/badge/Data-DEMO%20MODE-yellow)](/)
[![AI Provider](https://img.shields.io/badge/AI-Groq%20API-blue)](https://console.groq.com)
[![Language](https://img.shields.io/badge/Language-Gujarati%20%7C%20Hindi%20%7C%20English-green)](/)

An AI-powered agricultural market intelligence platform built for Gujarat farmers. Helps farmers make better decisions about cotton and groundnut prices, buyers, selling timing, storage, quality, and income.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.9+ 
- A free Groq API key from [console.groq.com](https://console.groq.com)

### 2. Install Dependencies
```bash
cd kisanmitra-ai
pip install -r requirements.txt
```

### 3. Configure Environment
```bash
# Copy the example env file
copy .env.example .env    # Windows
cp .env.example .env      # Mac/Linux

# Edit .env and add your Groq API key
# GROQ_API_KEY=your_actual_key_here
```

### 4. Start the Server
```bash
cd server
python app.py
```

### 5. Open the App
Open your browser at: **http://localhost:5000**

---

## 🏗️ Architecture

```
kisanmitra-ai/
├── server/                    # Python Flask backend
│   ├── app.py                 # Entry point
│   ├── routes/
│   │   └── api_routes.py      # All API endpoints
│   ├── agents/
│   │   └── agents.py          # 5 specialized AI agents + orchestrator
│   ├── services/
│   │   └── groq_service.py    # Groq API integration (streaming)
│   └── data/
│       └── demo_data.py       # Demo market data (clearly labeled)
│
├── public/
│   └── index.html             # Complete frontend SPA
│
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🤖 AI Agent System

The platform uses an **agentic AI architecture** with a central orchestrator and 5 specialized agents:

| Agent | Responsibility |
|-------|---------------|
| 🧠 **KisanMitra Orchestrator** | Routes requests to appropriate agents |
| 💰 **Mandi Price Intelligence Agent** | Current prices, trends, historical data, MSP comparison |
| 🤝 **Buyer Matching Agent** | Find and compare buyers, match by quantity/location/quality |
| ⏳ **Sell-or-Store Advisor** | Calculate whether to sell now, store, or partially sell |
| 🔬 **Crop Quality Assistant** | Visual/description-based quality assessment |
| 📊 **Farmer Income Assistant** | Income calculation, scenario comparison |

---

## 💬 Supported Languages

- **Gujarati** (ગુજરાતી) — default
- **Hindi** (हिंदी)
- **English**
- **Roman Gujarati** (e.g., "cotton no bhav", "kapas vechan")

### Example Queries
```
"Aaje cotton no bhav ketlo che?"
"આજે કપાસનો ભાવ કેટલો છે?"
"I have 20 quintal cotton. Should I sell now?"
"Rajkot ma groundnut no bhav?"
"Mara 30 quintal cotton mate best buyer kon che?"
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Main chat with streaming SSE |
| POST | `/api/agents/mandi` | Mandi price agent |
| POST | `/api/agents/buyer` | Buyer matching agent |
| POST | `/api/agents/storage` | Sell/store advisor |
| POST | `/api/agents/quality` | Quality assessment |
| POST | `/api/agents/income` | Income calculator |
| GET | `/api/market/prices` | Demo market prices |
| GET | `/api/market/history` | Price history |
| GET | `/api/market/forecast` | Price forecast |
| GET | `/api/buyers` | Buyer database |
| GET | `/api/health` | Health check |

---

## ⚙️ Configuration

All configuration is in `.env`:

```env
# Required
GROQ_API_KEY=your_groq_api_key_here

# Model configuration (centralized — change here to switch models)
AI_MODEL=meta-llama/llama-4-scout-17b-16e-instruct

# Optional
PORT=5000
FLASK_DEBUG=false
```

### Supported Models (via Groq)
- `meta-llama/llama-4-scout-17b-16e-instruct` ← recommended
- `llama-3.3-70b-versatile` — more powerful
- `llama-3.1-8b-instant` — fastest
- `gemma2-9b-it` — alternative

---

## 🔵 Demo Mode

The application runs in **Demo Mode** by default. All demo data is clearly labeled:
- 🔵 **DEMO DATA** — Not live verified market prices
- 🟡 **AI ESTIMATE** — AI-generated forecasts and recommendations

Demo data includes:
- Cotton & groundnut prices for 10 Gujarat locations
- 7 sample buyers (ginning mills, traders, oil mills, exporters)
- 30-day historical price data
- 7/14/30-day forecasts
- MSP data for Kharif 2024-25

---

## 🔒 Security

- **GROQ_API_KEY** is never exposed to the browser
- All AI calls go through the Flask backend
- API keys are stored in `.env` (never committed)
- Input validation on all endpoints
- No internal errors exposed to users

---

## 🌐 Features

- ✅ ChatGPT-like streaming chat interface
- ✅ Collapsible sidebar with chat history
- ✅ Welcome screen with quick-action cards
- ✅ Markdown rendering (tables, headings, bold, lists)
- ✅ Copy, thumbs up/down, regenerate response
- ✅ Voice input (Chrome/Edge with Gujarati support)
- ✅ Image upload for quality assessment
- ✅ Market dashboard with price charts
- ✅ Buyer marketplace with filters
- ✅ Price forecast page
- ✅ Storage/sell advisor calculator
- ✅ Quality grading interface
- ✅ Income dashboard with scenario comparison
- ✅ Farmer profile with crop data
- ✅ Chat memory and history
- ✅ Mobile responsive design
- ✅ Dark theme
- ✅ Keyboard shortcuts

---

## 📱 Responsive Design

- Desktop: Full sidebar + chat
- Tablet: Collapsible sidebar
- Mobile: Drawer navigation, touch-friendly UI

---

## 🏆 Built for

**IBM Hackathon — AI-Powered Cotton & Groundnut Market Linkage Platform**

Target users: Cotton and groundnut farmers in Gujarat, India.

---

## ⚠️ Important Disclaimers

1. **Demo Data**: All market prices in this application are DEMO DATA for demonstration purposes only. Not verified live mandi prices.
2. **AI Estimates**: Price forecasts are AI-generated estimates. Never guaranteed.
3. **Quality Assessment**: AI visual quality analysis is preliminary only. Official grading required.
4. **Financial Decisions**: Always consult local agricultural experts and official sources before making major selling decisions.
