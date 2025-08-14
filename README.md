# Thrads.ai - AI-Powered Email Copy Generator

AI-powered email copy generation using real-time trend analysis. Built with Amazon Bedrock AgentCore Runtime and Strands Agents to demonstrate AI value for marketing teams.

## 🎯 Project Goal

**Prove AI Value**: Generate compelling email copy for prospects by leveraging real-time social media trends and AI-powered content generation.

**Key Features**:
- **Prospect Discovery**: Find potential customers from ProductHunt
- **Trend Collection**: Real-time trends from YouTube, Twitter, Google Trends
- **AI Scoring**: LLM-powered trend relevance and authenticity validation
- **Email Generation**: Personalized marketing emails with trend context
- **Interactive UI**: Streamlit frontend with execution trail visualization

## 🏗️ Architecture

**Streamlit Frontend** → **AgentCore Runtime** → **4 Specialized Agents** → **15 Tools** → **External APIs**

- **Runtime**: Amazon Bedrock AgentCore with Strands Swarm Multi-Agent Pattern
- **Model**: Claude 3.7 Sonnet (`eu.anthropic.claude-3-7-sonnet-20250219-v1:0`)
- **Agents**: Trend Researcher, Trend Scorer, Copy Writer, Search Specialist
- **Tools**: 15 specialized @tool functions for API integration
- **Data**: DynamoDB caching + S3 storage
- **APIs**: ProductHunt, YouTube, Twitter, Google Trends, DuckDuckGo

## 🚀 Quick Start

### Prerequisites
- AWS CLI configured with valid credentials for `eu-west-1` region
- Python 3.11+
- Node.js 18+ (for CDK deployment - optional)

### 1. Setup Configuration

```bash
# Clone and setup
git clone <repository-url>
cd thrads/bedrock-agents-cdk

# Copy example config and add your API keys
cp config.example.py config.py
# Edit config.py and add your API keys or set environment variables:
# export PRODUCTHUNT_API_KEY="your_key"
# export YOUTUBE_API_KEY="your_key" 
# export TWITTER_BEARER_TOKEN="your_token"
```

### 2. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements_streamlit.txt
```

### 3. Run Swarm Runtime

```bash
# Start Swarm AgentCore Runtime
python thrads_swarm_runtime.py
```

**AgentCore will start on:** `http://127.0.0.1:8080`
- Health check: `http://127.0.0.1:8080/ping`
- Agent endpoint: `http://127.0.0.1:8080/invocations`

### 4. Launch Streamlit Frontend

```bash
# In a new terminal
source venv/bin/activate
# Install streamlit if not already installed
pip install streamlit
streamlit run streamlit_app.py
```

**Streamlit will open:** `http://localhost:8501`

### 5. Deploy AWS Infrastructure (Optional)

```bash
# Install CDK dependencies
npm install -g aws-cdk
npm install

# Deploy to AWS (requires valid AWS credentials)
cdk bootstrap --region eu-west-1
cdk deploy --region eu-west-1
```

## 🧪 Testing the System

### Step 1: Start Swarm Runtime
```bash
# Terminal 1: Start the swarm runtime
cd bedrock-agents-cdk
source venv/bin/activate
python thrads_swarm_runtime.py

# Should see:
# INFO:thrads_swarm_runtime:🚀 Starting Thrads.ai Swarm Runtime...
# INFO:thrads_swarm_runtime:🤖 Created 4 specialized agents
# INFO:thrads_swarm_runtime:🐝 Creating swarm with config...
```

### Step 2: Launch Streamlit Frontend
```bash
# Terminal 2: Start the frontend
cd bedrock-agents-cdk
source venv/bin/activate
streamlit run streamlit_app.py

# Opens browser at http://localhost:8501
```

### Step 3: Test Swarm Collaboration

**Via Streamlit UI:**
1. Select customer type (Publisher/Advertiser)
2. Choose industry category
3. Set number of prospects (1-5)
4. Click "🚀 Generate Thrads Campaign"
5. Watch agents collaborate autonomously

**Via Direct API:**
```bash
# Test swarm directly
curl -X POST http://127.0.0.1:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Generate a complete Thrads campaign for Publishers in SaaS Tools industry. Target 2 prospects in US region with goal: Increase Ad Revenue. Use autonomous agent collaboration."}'
```

### Expected Swarm Behavior:
1. **trend_researcher** discovers ProductHunt prospects and collects trends
2. **trend_scorer** scores and validates trend relevance
3. **copy_writer** generates personalized emails
4. **search_specialist** provides additional research if needed

### Success Indicators:
- ✅ AgentCore health check passes (sidebar shows "✅ AgentCore Online")
- ✅ Real ProductHunt data retrieved (company names like "Snowglobe", "Macaron AI")
- ✅ Agent handoffs visible in execution trail ("🤝 Autonomous agent collaboration completed")
- ✅ Email copy generated and displayed in Campaign Results section
- ✅ Swarm metadata shows agents_used, handoffs, and execution time

### Common Issues:
- **ExpiredTokenException**: Run `aws configure` or refresh AWS credentials
- **AgentCore Offline**: Ensure `thrads_swarm_runtime.py` is running on port 8080
- **Import Errors**: Activate virtual environment with `source venv/bin/activate`

## 🛠️ System Components

### Swarm Agents & Tools

| Agent | Tools | Purpose |
|-------|-------|----------|
| **Trend Researcher** | `product_hunt_discover`, `get_youtube_trends`, `get_twitter_trends`, `google_trends_fetch`, `save_prospects`, `save_trend_data` | Discover prospects and collect trends |
| **Trend Scorer** | `score_trend_relevance`, `validate_trend_authenticity`, `rank_trends` | Score and validate trends |
| **Copy Writer** | `generate_prospect_email`, `create_thrads_pitch`, `save_email_copy` | Generate personalized emails |
| **Search Specialist** | `internet_search` | Web search capabilities |

### Configuration

All settings centralized in `config.py`:
- **Model**: `eu.anthropic.claude-3-7-sonnet-20250219-v1:0`
- **Region**: `eu-west-1`
- **Tables**: DynamoDB for trends, prospects, campaigns
- **Storage**: S3 for brand knowledge base

## 📊 Frontend Features

**Streamlit Interface**:
- **AgentCore Status**: Real-time health monitoring
- **Swarm Mode**: 4 specialized agents with autonomous handoffs
- **Execution Trail**: Visual agent/tool usage tracking
- **Response Display**: Clean output with debug view
- **Error Handling**: Comprehensive error reporting

## 🔧 Development

### Project Structure
```
bedrock-agents-cdk/
├── thrads_swarm_runtime.py          # Main Swarm Runtime
├── streamlit_app.py                 # Frontend interface
├── config.py                        # Configuration (gitignored)
├── config.example.py                # Example configuration
├── swarm_config.py                  # Swarm configuration
├── swarm_agents/                    # Agent implementations
│   ├── trend_researcher.py          # Prospect & trend collection
│   ├── trend_scorer.py              # AI-powered scoring
│   ├── copy_writer.py               # Email generation
│   └── search_specialist.py         # Web search
├── lambda/                          # Agent tool implementations
│   ├── trend_acquisition_agent/     # Trend collection tools
│   ├── trend_scoring_agent/         # Scoring tools
│   ├── copy_generation_agent/       # Email generation tools
│   └── search_agent/                # Search tools
├── bedrock_agents_cdk_stack.py      # AWS infrastructure
└── requirements.txt                 # Dependencies
```

### Environment Variables
```bash
# Required API keys for full functionality
export PRODUCTHUNT_API_KEY="your_producthunt_key"
export YOUTUBE_API_KEY="your_youtube_key"
export TWITTER_BEARER_TOKEN="your_twitter_token"

# Optional AWS configuration
export AWS_REGION="eu-west-1"
export TRENDS_TABLE="thrads-trends"
export PROSPECTS_TABLE="thrads-prospects"
```

## 🐝 Swarm Multi-Agent Pattern

**Autonomous Collaboration**: Agents hand off to each other based on expertise and task requirements
- **trend_researcher** → **trend_scorer** → **copy_writer** → **search_specialist** (if needed)
- **Safety Configuration**: Max 15 handoffs, 20 iterations, 20min timeout, ping-pong detection
- **Shared Context**: All agents have access to full conversation history and working memory

---

**Built with Amazon Bedrock AgentCore Runtime + Strands Agents**