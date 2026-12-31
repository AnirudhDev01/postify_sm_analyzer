# Postify — Social Media Post Analyzer

An end-to-end LLM application built with **LangChain**, **Google Gemini (`gemini-3.5-flash-lite`)**, **Gradio**, **Langfuse (v3)**, **Redis**, and **input/output guardrails** to analyze social media posts and return consistent, structured insights.

> Built for **Project 1 — LLM Application Engineer Internship** at **Innomatics Research Labs**.

## Problem Statement
Brands and creators publish dozens of posts every month—announcements, tips, promotions, and updates. Reviewing them manually often leads to inconsistent labeling, where one person calls a post "informative" and another calls it "promotional."

**Postify** solves this by analyzing raw social media post text using only the provided content and returning consistent labels across four dimensions:
1. **Tone:** `Positive` | `Negative` | `Neutral` | `Urgent`
2. **Intent:** `Promotion` | `Information` | `Emotional` | `Engagement` | `Complaint`
3. **Communication Style:** `Announcement` | `Promotion` | `Direct` | `Information`
4. **Factual Summary:** A concise 1–2 sentence summary grounded strictly in the input text.

## Project Objectives
- Classify social media posts consistently using a fixed label taxonomy.
- Prevent invalid, empty, too-short, or prompt-injection inputs before they reach the LLM.
- Speed up repeated queries and reduce API calls using Redis caching.
- Track latency, token usage, and execution traces with Langfuse v3 observability.
- Evaluate model accuracy against a curated golden dataset (`data/golden_posts.jsonl`).
- Provide an interactive, shareable web interface using Gradio deployed on Render.

## Workflow & Architecture
```text
Raw Social Media Post
        │
        ▼
Input Guardrails (empty, length 10–2000 chars, prompt-injection check)
        │
        ▼
Redis Cache Lookup (SHA-256 key on normalized text)
   ├── HIT  ──► Return cached JSON immediately
   └── MISS ──► LangChain RunnableParallel (4 Gemini calls + Langfuse v3 trace)
                        │
                        ▼
                Output Guardrails (strict taxonomy normalization)
                        │
                        ▼
                Save to Redis & return structured output to Gradio UI
```

## Technologies & Tools Used
- **LLM & Orchestration:** Google Gemini (`gemini-3.5-flash-lite`), LangChain (`RunnableParallel`, `RunnableLambda`, `ChatPromptTemplate`)
- **Frontend / UI:** Gradio
- **Observability & Evaluation:** Langfuse (v3 SDK), Golden dataset (`data/golden_posts.jsonl`)
- **Caching:** Redis (with graceful fallback when Redis is unavailable)
- **Guardrails:** Custom input and output validation (`postify/guardrails.py`)
- **Packaging & Environment:** `uv`, Python 3.10+, Pydantic
- **Deployment:** Render (Web Service)

## Project Structure
```text
social_media_post_analyzer/
├── postify/                 # Core app (config, guardrails, cache, observability, pipeline, app)
├── scripts/                 # evaluate.py, upload_langfuse.py, convert_data.py
├── data/                    # golden_posts.jsonl (12 curated social media test posts)
├── notebooks/               # Original Colab prototyping notebook
├── docs/                    # Architecture, testing, and labelling rules
├── .env.example             # Environment variable template
├── pyproject.toml           # Dependencies & `uv run postify` entry point
├── uv.lock                  # Locked dependency versions
└── requirements.txt         # Standard pip dependencies (for Render)
```

## Installation & Execution Instructions

### Local Setup (with `uv`)
1. **Clone the repository**
   ```bash
   git clone [https://github.com/AnirudhDev01/postify.git](https://github.com/AnirudhDev01/postify.git)
   cd postify
   ```
2. **Install dependencies and register the CLI shortcut**
   ```bash
   uv sync
   ```
3. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Add your `GEMINI_API_KEY`, and optionally `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`, and `REDIS_URL`. *(Never commit `.env`.)*
4. **Start Redis locally (optional)**
   ```bash
   docker run -d -p 6379:6379 redis:7-alpine
   ```
5. **Run the Gradio application**
   ```bash
   uv run postify
   ```
   Open `http://localhost:7860` in your browser.

### Evaluation & Langfuse Dataset
- **Upload the golden dataset to Langfuse (`postify-golden-posts`):**
  ```bash
  uv run python -m scripts.upload_langfuse
  ```
- **Run local evaluation** (includes an 18-second delay between posts to stay within the Gemini Free Tier 15 RPM limit):
  ```bash
  uv run python -m scripts.evaluate
  ```

## Key Features & Implementation Details
- **Parallel LangChain Pipeline:** Uses `RunnableParallel` to run Tone, Intent, Communication Style, and Summary chains concurrently.
- **Interactive Gradio UI:** Includes built-in example posts, a Redis cache toggle, cache-hit badge, and latency readout.
- **Redis SHA-256 Caching:** Hashes normalized post text to avoid redundant LLM calls on repeated inputs, with automatic fallback if Redis isn't running.
- **Langfuse v3 Observability:** Records traces, latency, token usage, and individual parallel LLM calls.
- **Input & Output Guardrails:** Blocks empty, out-of-range (10–2000 chars), and prompt-injection inputs, and normalizes model outputs against the allowed taxonomy.
- **Cloud-Ready Port Binding:** `postify/app.py` binds to `0.0.0.0` and reads `PORT` from the environment (`7860` locally, injected automatically on Render).

## Deployment / Demo Link
<!-- - **Live App (Render):** Add your live `https://<your-app>.onrender.com` URL here after deploying. -->
- **Render Settings:**
  - **Build Command:** `pip install -r requirements.txt`
  - **Start Command:** `python -m postify.app`
  - **Environment Variables:** `GEMINI_API_KEY`, `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`