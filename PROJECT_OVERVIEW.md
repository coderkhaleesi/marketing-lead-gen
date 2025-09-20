## Thrads.ai — Project Overview

Thrads.ai generates high‑quality marketing email copy by discovering prospects, collecting real‑time social trends, validating and scoring relevance, and composing personalized emails — all orchestrated by a self‑organizing multi‑agent swarm running on Amazon Bedrock AgentCore.

### What this project delivers

- **Prospect discovery** from Product Hunt categories and collections
- **Trend collection** from YouTube, Reddit, Hacker News, Google Trends, GitHub
- **Trend validation and scoring** with safe throttling and fallbacks
- **Personalized email generation** with trend context and business value
- **Streamlit UI** for running and visualizing end‑to‑end campaigns
- **Local development mode** (JSON files) and **production mode** (DynamoDB/S3)

---

## Architecture

Streamlit Frontend → AgentCore Runtime → Multi‑Agent Swarm → Specialized Tools → External APIs → Storage

- **Frontend**: `bedrock-agents-cdk/streamlit_app.py` (+ `pages/1_📊_Campaign_Data.py`)
- **Runtime**: `bedrock-agents-cdk/src/thrads/swarm_runtime.py` (Bedrock AgentCore app)
- **Agents (6)**: Discovery, Trend Collection, Validation, Scoring, Content, Parallel Research
- **Tools (selection)**: ProductHunt discovery, YouTube/Reddit/HN/GitHub trends, Google Trends validation, parallel collectors, data persistence
- **External APIs**: ProductHunt, YouTube Data API, Reddit, Hacker News, Google Trends (PyTrends), GitHub
- **Storage**:
  - Development: JSON files under `bedrock-agents-cdk/local_data/`
  - Production: DynamoDB (prospects, trends, campaigns) + S3 (brand knowledge)

---

## Key components

### Frontend (Streamlit)

- Main UI: `bedrock-agents-cdk/streamlit_app.py`
- Campaign data page: `bedrock-agents-cdk/pages/1_📊_Campaign_Data.py`
- Shows runtime health, live progress, agents used, handoffs, and campaign results

### Swarm Runtime (AgentCore)

- Entrypoint app: `bedrock-agents-cdk/src/thrads/swarm_runtime.py`
- Uses `BedrockAgentCoreApp` and Strands `Swarm`
- Reads config from `bedrock-agents-cdk/config.py` (loads `.env`)
- Logs to `bedrock-agents-cdk/local_data/logs/thrads.log` in development

### Agents (specialists)

Located in `bedrock-agents-cdk/src/thrads/agents/`:

- `discovery_agent.py`: Prospects from ProductHunt; company research
- `trend_collection_agent.py`: Multi‑source trend gathering (parallel first, then fallbacks)
- `validation_agent.py`: Google Trends‑based validation with exponential backoff
- `scoring_agent.py`: Relevance scoring and ranking
- `content_agent.py`: Email copy and pitch generation
- `parallel_research_agent.py`: Concurrent content analysis on URLs

### Tools (selected)

Located in `bedrock-agents-cdk/src/thrads/tools/`:

- Discovery/Research: `producthunt_discovery_tool.py`, `company_research_tool.py`
- Trends: `youtube_trends_tool.py`, `reddit_trends_tool.py`, `hackernews_trends_tool.py`, `github_trends_tool.py`, `category_trends_tool.py`
- Validation/Scoring: `google_validation_tool.py`, `trend_scoring_tools.py`
- Parallel collectors: `parallel_trend_collector.py`, `parallel_content_analyzer.py`
- Persistence: `data_persistence_tool.py` (prospects, trends, campaigns)
- Emails: `email_generation_tools.py`, `content_analyzer_tool.py`

### Configuration

- Single source of truth: `bedrock-agents-cdk/config.py`
- Loads `.env` from `bedrock-agents-cdk/.env`
- Region‑aware Bedrock model IDs with automatic normalization
- Development vs production storage selection

---

## Directory structure (high level)

```
/bedrock-agents-cdk
  ├─ src/thrads/
  │  ├─ swarm_runtime.py            # AgentCore + Swarm runtime
  │  ├─ agents/                     # Specialist agent implementations
  │  └─ tools/                      # @tool functions (APIs, persistence, parallel)
  ├─ pages/1_📊_Campaign_Data.py     # Streamlit data analysis page
  ├─ streamlit_app.py               # Main Streamlit UI
  ├─ config.py                      # Central configuration (uses .env)
  ├─ local_data/                    # Dev JSON db + logs + storage
  ├─ scripts/start_runtime.py       # Helper to run runtime with flags
  ├─ scripts/start_frontend.py      # Helper to run Streamlit
  └─ src/thrads/infrastructure/     # CDK stack for AWS infra
```

Note: A prototype UI also exists at repository root `streamlit_app.py` for demo/mocks.

---

## Setup and prerequisites

- Python 3.11+
- AWS credentials configured (for Bedrock + optional DynamoDB/S3 use)
- API keys as available (ProductHunt, YouTube, optional others)

### 1) Create a virtual environment and install deps

```bash
cd bedrock-agents-cdk
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements_streamlit.txt
```

### 2) Configure environment (.env)

Create `bedrock-agents-cdk/.env`:

```env
# AWS
AWS_REGION=eu-west-1
AWS_PROFILE=default

# Bedrock (inference profile IDs are region-prefixed; config normalizes automatically)
# BEDROCK_MODEL_ID=eu.anthropic.claude-3-7-sonnet-20250219-v1:0

# External APIs
PRODUCTHUNT_TOKEN=your_producthunt_token
YOUTUBE_API_KEY=your_youtube_key
TWITTER_BEARER_TOKEN=your_twitter_token

# Optional throttling overrides
GOOGLE_TRENDS_MAX_KEYWORDS=3
GOOGLE_TRENDS_BASE_DELAY=5
GOOGLE_TRENDS_MAX_RETRIES=4
```

### 3) Start the AgentCore swarm runtime

Option A — direct:

```bash
cd bedrock-agents-cdk
source venv/bin/activate
python src/thrads/swarm_runtime.py
# AgentCore: http://127.0.0.1:8080
# Health:    http://127.0.0.1:8080/ping
```

Option B — helper script (choose region/profile at launch):

```bash
cd bedrock-agents-cdk
source venv/bin/activate
python scripts/start_runtime.py --region eu-west-1 --profile default
```

### 4) Launch the Streamlit frontend

Option A — direct:

```bash
cd bedrock-agents-cdk
source venv/bin/activate
streamlit run streamlit_app.py
# Opens at http://localhost:8501
```

Option B — helper script:

```bash
cd bedrock-agents-cdk
source venv/bin/activate
python scripts/start_frontend.py --region eu-west-1 --profile default
```

---

## Using the system

### Via Streamlit UI

1. Select customer type and industry/category (with ProductHunt collection filters)
2. Choose number of prospects and region
3. Click “Generate AI Campaign”
4. Watch real‑time status, handoffs, and results
5. Explore saved data in the “📊 Campaign Data” page

### Via HTTP API (AgentCore)

```bash
curl -X POST http://127.0.0.1:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Generate a complete Thrads campaign for Publishers in AI Tools & APIs. Target 2 prospects in US."}'
```

Response includes `swarm_result` with agents used, handoffs, execution metrics, and content.

---

## Data model and storage

### Development mode (default)

- JSON files under `bedrock-agents-cdk/local_data/`:
  - `db/prospects.json`
  - `db/trends.json`
  - `db/email_campaigns.json`
  - `logs/thrads.log`
- `session_id` is included across all records for easy analysis

### Production mode

- DynamoDB tables (config‑driven names): prospects, trends, email campaigns
- S3 for brand knowledge base content

Persistence handled by `data_persistence_tool.py` with safe typing, TTLs, and batching.

---

## Reliability and performance

- Parallel collection with `parallel_trend_collector.py` (YouTube, Google Trends, GitHub, HN, Reddit)
- Exponential backoff for Google Trends; configurable RPMs per API in config
- Execution safety: handoff/iteration/timeouts at swarm level
- Error handling and graceful degradation with clear UI feedback

---

## Troubleshooting

- “Swarm Runtime Offline” → ensure runtime on port 8080; check `.env` and AWS creds
- “UnrecognizedClientException” → set profile/region; verify DynamoDB permissions if using prod mode
- “ProductHunt API Error” → validate `PRODUCTHUNT_TOKEN`; watch rate limits
- Google Trends rate limiting → backoff parameters in `.env`
- Logs → `bedrock-agents-cdk/local_data/logs/thrads.log`

---

## Tests

- Sample tests in `bedrock-agents-cdk/test_github_trends.py`, `bedrock-agents-cdk/test_hn_integration.py`

Run with the project venv active:

```bash
cd bedrock-agents-cdk
pytest -q
```

---

## AWS infrastructure (optional)

- CDK app in `bedrock-agents-cdk/src/thrads/infrastructure/` (`bedrock_agents_cdk_stack.py`)
- Typical flow (after `npm install` in the CDK project):

```bash
cd bedrock-agents-cdk
npm install -g aws-cdk
npm install
cdk bootstrap --region eu-west-1
cdk deploy --region eu-west-1
```

---

## Notes

- Bedrock model identifiers are normalized to your `AWS_REGION` (e.g., `eu.anthropic.claude-3-7-sonnet-20250219-v1:0`). You may set `BEDROCK_MODEL_ID` explicitly; it will be region‑corrected.
- Root‑level `streamlit_app.py` is a prototype/mock aligned to the architecture for demos; the production‑style app lives under `bedrock-agents-cdk/`.
- Business taxonomy for selection UI lives in `bedrock-agents-cdk/thrads_categories.json`.

For deeper internals, see `bedrock-agents-cdk/README.md` and `PROTOTYPE_ARCHITECTURE.md`.
