# Thrads.ai - AI-Powered Email Copy Generator

AI-powered email copy generation using real-time trend analysis and multi-agent collaboration. Built with Amazon Bedrock AgentCore Runtime and Strands Agents to demonstrate AI value for marketing teams.

## 🎯 Project Overview

**Mission**: Generate compelling email copy for prospects by leveraging real-time social media trends and AI-powered content generation.

**Key Features**:
- **Prospect Discovery**: Find potential customers from ProductHunt
- **Trend Collection**: Real-time trends from YouTube, Twitter, Google Trends
- **AI Scoring**: LLM-powered trend relevance and authenticity validation
- **Email Generation**: Personalized marketing emails with trend context
- **Interactive UI**: Streamlit frontend with execution trail visualization

## 🏗️ Architecture

**Streamlit Frontend** → **AgentCore Runtime** → **6 Specialized Agents** → **15+ Tools** → **External APIs**

- **Runtime**: Amazon Bedrock AgentCore with Strands Swarm Multi-Agent Pattern
- **Model**: Claude 3.7 Sonnet (`eu.anthropic.claude-3-7-sonnet-20250219-v1:0`)
- **Agents**: Discovery, Trend Collection, Validation, Scoring, Content Generation, Parallel Research
- **Tools**: 15+ specialized @tool functions for API integration
- **Data**: DynamoDB individual records + S3 storage
- **APIs**: ProductHunt, YouTube, Twitter, Google Trends, DuckDuckGo

## 🚀 Quick Start

### Prerequisites
- AWS CLI configured with `isengard-development` profile for `eu-west-1` region
- Python 3.11+
- API Keys: ProductHunt, YouTube, Twitter (optional but recommended)

### 1. Setup Configuration

```bash
# Clone and setup
git clone <repository-url>
cd thrads/bedrock-agents-cdk

# Copy example config and add your API keys
cp .env.example .env
# Edit .env and add your API keys:
# PRODUCTHUNT_TOKEN="your_token"
# YOUTUBE_API_KEY="your_key" 
# TWITTER_BEARER_TOKEN="your_token"
```

### 2. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements_streamlit.txt
pip install aiohttp  # For parallel processing
```

### 3. Run Swarm Runtime

```bash
# Start Strands Swarm AgentCore Runtime
python src/thrads/swarm_runtime.py
```

**AgentCore will start on:** `http://127.0.0.1:8080`
- Health check: `http://127.0.0.1:8080/ping`
- Agent endpoint: `http://127.0.0.1:8080/invocations`

### 4. Launch Streamlit Frontend

```bash
# In a new terminal
source venv/bin/activate
streamlit run streamlit_app.py
```

**Streamlit will open:** `http://localhost:8501`

## 🧪 Testing the System

### Step 1: Start Swarm Runtime
```bash
# Terminal 1: Start the swarm runtime
python src/thrads/swarm_runtime.py

# Should see:
# 🚀 Starting Thrads.ai Self-Organizing Swarm Runtime...
# 🐝 Creating self-organizing swarm with 6 specialist agents
```

### Step 2: Launch Streamlit Frontend
```bash
# Terminal 2: Start the frontend
streamlit run streamlit_app.py
# Opens browser at http://localhost:8501
```

### Step 3: Test Multi-Agent Collaboration

**Via Streamlit UI:**
1. Select customer type (Publisher/Advertiser)
2. Choose industry category (e.g., "AI & ML Platforms" → "AI Tools & APIs")
3. Set collection filter ("Featured Today", "Trending This Week")
4. Set number of prospects (1-5)
5. Click "🚀 Generate Thrads Campaign"
6. Watch agents collaborate autonomously

**Expected Swarm Behavior:**
1. **discovery_agent** discovers ProductHunt prospects with category filtering
2. **trend_collection_agent** collects trends from multiple sources
3. **validation_agent** validates trends with Google Trends (with throttling)
4. **scoring_agent** scores and ranks trend relevance
5. **content_agent** generates personalized emails
6. **parallel_research_agent** handles concurrent content analysis

## 📊 System Components

### Multi-Agent Swarm

| Agent | Tools | Purpose |
|-------|-------|----------|
| **Discovery Agent** | `discover_producthunt_prospects`, `research_company_background`, `save_prospects_data` | Find and research prospects |
| **Trend Collection Agent** | `collect_youtube_trends`, `collect_twitter_trends`, `collect_category_trends` | Gather trending content |
| **Validation Agent** | `validate_with_google_trends` | Validate trends with exponential backoff |
| **Scoring Agent** | `score_trend_relevance`, `rank_trends` | Score and rank trends |
| **Content Agent** | `generate_prospect_email`, `create_thrads_pitch`, `save_email_copy` | Generate personalized emails |
| **Parallel Research Agent** | `batch_content_analysis`, `analyze_urls_parallel` | Concurrent content analysis |

### Configuration

All settings centralized in `config.py`:
- **Model**: `eu.anthropic.claude-3-7-sonnet-20250219-v1:0`
- **Region**: `eu-west-1`
- **Profile**: `isengard-development`
- **Tables**: Individual DynamoDB records for better querying
- **Storage**: S3 for brand knowledge base

## 🔧 Key Features

### Real-Time Progress Tracking
- **Swarm Collaboration**: Shows actual agent handoffs
- **Progress Indicators**: Real-time status updates
- **Agent Metadata**: Execution time, handoff count, token usage

### Enhanced Content Analysis
- **URL Content Extraction**: BeautifulSoup + AI summarization
- **Parallel Processing**: Up to 10 URLs concurrently with throttling
- **AI Summaries**: Marketing-focused content summaries
- **Key Insights**: Bullet points of important information

### Intelligent API Management
- **Rate Limiting**: Exponential backoff for Google Trends
- **Throttling**: Configurable concurrent request limits
- **Error Handling**: Graceful degradation on API failures
- **Fallback Systems**: Robust error recovery

### Professional Data Storage
- **Individual Records**: Each prospect/trend/email as separate DynamoDB item
- **Better Querying**: Efficient filtering and display
- **Decimal Handling**: Proper DynamoDB Decimal type conversion
- **Session Tracking**: Consistent session_id across all data

## 📱 Frontend Features

**Streamlit Interface**:
- **Swarm Status**: Real-time runtime health monitoring
- **Category Selection**: Hierarchical business model selection
- **Progress Tracking**: Visual agent collaboration progress
- **Campaign Data**: Professional data analysis page
- **Error Handling**: Comprehensive error reporting with fallbacks

## 🛠️ Development

### Project Structure
```
bedrock-agents-cdk/
├── streamlit_app.py                 # Main Streamlit frontend
├── src/thrads/swarm_runtime.py      # Strands Swarm AgentCore runtime
├── config.py                        # Centralized configuration
├── pages/1_📊_Campaign_Data.py      # Data analysis page
├── src/thrads/agents/               # Multi-agent specialists
│   ├── discovery_agent.py           # Prospect discovery
│   ├── trend_collection_agent.py    # Trend gathering
│   ├── validation_agent.py          # Google Trends validation
│   ├── scoring_agent.py             # Trend scoring
│   ├── content_agent.py             # Email generation
│   └── parallel_research_agent.py   # Concurrent analysis
├── src/thrads/tools/                # Specialized tools
│   ├── producthunt_discovery_tool.py
│   ├── google_validation_tool.py
│   ├── parallel_content_analyzer.py
│   ├── data_persistence_tool.py
│   └── ...
└── thrads_categories.json           # Business model taxonomy
```

### Environment Variables
```bash
# Required for full functionality
export PRODUCTHUNT_TOKEN="your_producthunt_token"
export YOUTUBE_API_KEY="your_youtube_key"
export TWITTER_BEARER_TOKEN="your_twitter_token"

# AWS Configuration
export AWS_REGION="eu-west-1"
export AWS_PROFILE="isengard-development"
```

## 🐝 Multi-Agent Collaboration

**Autonomous Swarm Pattern**: Agents self-organize and hand off tasks based on expertise
- **Dynamic Coordination**: Agents decide when to collaborate
- **Shared Context**: Full conversation history and working memory
- **Safety Mechanisms**: Max handoffs, iterations, timeout protection
- **Intelligent Routing**: Swarm determines optimal agent for each task

**Collaboration Flow**:
1. **discovery_agent** finds prospects → hands off to **trend_collection_agent**
2. **trend_collection_agent** gathers trends → hands off to **validation_agent**
3. **validation_agent** validates trends → hands off to **scoring_agent**
4. **scoring_agent** ranks trends → hands off to **content_agent**
5. **content_agent** generates emails → **parallel_research_agent** if needed

## 🚨 Troubleshooting

### Common Issues

**"Swarm Runtime Offline"**:
- Ensure `python src/thrads/swarm_runtime.py` is running
- Check port 8080 is available
- Verify AWS credentials are valid

**"UnrecognizedClientException"**:
- Run `aws configure --profile isengard-development`
- Ensure profile has access to `eu-west-1` region
- Check DynamoDB table permissions

**"ProductHunt API Error"**:
- Verify `PRODUCTHUNT_TOKEN` in config
- Check API rate limits (60 requests/hour)
- Ensure GraphQL query format is correct

**"Google Trends Rate Limited"**:
- System uses exponential backoff (5s → 10s → 20s → 40s)
- Reduces to 3 keywords max per request
- Wait 60 seconds between validation attempts

## 📈 Performance & Scaling

- **Concurrent Processing**: Up to 10 URLs analyzed simultaneously
- **Intelligent Throttling**: Respects API rate limits
- **Caching**: 60-second cache for DynamoDB queries
- **Session Management**: Consistent tracking across all operations
- **Error Recovery**: Graceful degradation on partial failures

---

**Built with Amazon Bedrock AgentCore Runtime + Strands Agents Multi-Agent Swarm Pattern**

For questions or issues, check the troubleshooting section or review the agent logs in the terminal running the swarm runtime.