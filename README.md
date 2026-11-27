# AI-Powered Website Link Analysis API

A FastAPI REST service that extracts and cleans content from any public website URL and uses Large Language Models (Google Gemini with automatic Groq fallback) to generate structured business, competitor, search query, SEO, service, and target audience insights.

---

## Features & Architecture

- **Input Validation & Graceful Error Handling:** Uses Pydantic (`HttpUrl`) to reject malformed URLs (`422`) and `HTTPX` error handling for unreachable websites (`400`), timeouts (`504`), and upstream LLM outages (`502`).
- **Rich HTML Extraction:** Uses `BeautifulSoup4` to strip non-content tags (`<script>`, `<style>`, `<svg>`, `<iframe>`) and extract page title, meta description, Open Graph tags, headings (`<h1>`–`<h3>`), navigation links, and clean body text.
- **Strict 5-Section Structured JSON Output:**
  1. **Competitor vs. Your Brand Details** (minimum 3 competitors, strengths, weaknesses, competitive advantages, positioning opportunities)
  2. **Top 5 Target Search Queries** mapped across Google Search, Facebook, Instagram, LinkedIn, and X (Twitter) without fabricated search volumes
  3. **SEO Improvements** (primary, secondary, long-tail, and business keywords, SEO title, meta description, and supporting content ideas)
  4. **Top 5 Services** (explicitly labeled as *Extracted from website* or *Inferred recommendation*)
  5. **Target Audience Identification** (primary/secondary audiences, industry segments, business types, customer profiles, geography, pain points, interests, and marketing segments)
- **Dual-Provider Resilience:** Uses Google Gemini as the primary model and automatically fails over to Groq during traffic spikes.

---

## Setup & Running Locally

### 1. Clone & Activate Virtual Environment

```bash
git clone <your-public-repo-url>
cd Link_Analysis
python -m venv venv

# Windows PowerShell
.\venv\Scripts\Activate.ps1

# macOS / Linux
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and add at least one API key:

```env
GEMINI_API_KEY=your_google_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Start the Server

```bash
• FastAPI Backend: uvicorn app.main:app --host 0.0.0.0 --port 4000 (Docs at http://localhost:4000/docs)
• Streamlit Dashboard: streamlit run streamlit/frontend.py (http://localhost:8501)

```

- **Swagger UI Documentation:** `http://localhost:4000/docs`
- **Analysis Endpoint:** `POST http://localhost:4000/link-analysis`

### 5. Run Automated Tests

```bash
pytest
```

---

## Section 6: LLM Platform & Model Research – Cost, Speed & Accuracy

### A. LLM Platform Comparison

| Provider | Model Name | API Cost | Response Speed | Accuracy | Context Window | JSON Support | Recommendation |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Gemini** | `gemini-3.5-flash-lite` / `3.8-flash` | \$0.075–\$0.30 / 1M input; \$0.30–\$2.50 / 1M output (Free tier available) | Fast (~1.5–3.0s) | High multi-section business & SEO extraction accuracy | 1,000,000 tokens | Native Pydantic `response_schema` | **Primary Recommended Model** |
| **Groq (Meta Llama)** | `llama-4-scout` / `llama-3.3-70b` | \$0.11–\$0.59 / 1M input; \$0.34–\$0.79 / 1M output (Free tier available) | Ultra-Fast (~0.8–1.8s) | Strong structured synthesis & competitor mapping | 128,000 tokens | JSON Object Mode + Pydantic validation | **Recommended High-Speed Fallback** |
| **OpenAI** | `gpt-4o-mini` | \$0.15 / 1M input; \$0.60 / 1M out | Fast (~2.5–4.0s) | Very high instruction-following reliability | 128,000 tokens | Native Structured Outputs (`json_schema`) | Strong Paid Alternative |
| **Anthropic** | `claude-3-5-haiku` | \$0.80 / 1M input; \$4.00 / 1M out | Fast (~2.0–3.5s) | High nuance in positioning & audience profiling | 200,000 tokens | Tool-use / JSON mode | Higher-Cost Alternative |

### B. Best Model Selection

- **Primary Selection — Google Gemini Flash (`gemini-3.5-flash-lite` / `3.8-flash`):** Selected as the primary model because it supports native Pydantic `response_schema` enforcement (eliminating malformed JSON), provides a 1M-token context window capable of ingesting full landing pages without truncation, and offers the lowest cost per token with a free development tier.
- **Fallback Selection — Groq (`llama-4-scout`):** Paired as an automatic fallback provider to deliver sub-2-second LPU inference and ensure high availability when upstream free-tier endpoints experience temporary traffic spikes.
