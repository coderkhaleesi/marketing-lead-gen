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

**Streamlit Frontend** → **AgentCore Runtime** → **5 Specialized Agents** → **15 Tools** → **External APIs**

- **Runtime**: Amazon Bedrock AgentCore with streaming support
- **Model**: Claude 3.7 Sonnet (`eu.anthropic.claude-3-7-sonnet-20250219-v1:0`)
- **Agents**: Trend Agent, Trend Scorer, Copy Generator, Search Agent, Campaign Orchestrator
- **Tools**: 15 specialized @tool functions for API integration
- **Data**: DynamoDB caching + S3 storage
- **APIs**: ProductHunt, YouTube, Twitter, Google Trends, DuckDuckGo

## 🚀 Quick Start

### Prerequisites
- AWS CLI configured for `eu-west-1` region
- Python 3.11+
- Node.js 18+ (for CDK)

### 1. Deploy AWS Infrastructure (Optional)

```bash
# Clone and setup
git clone <repository-url>
cd thrads/bedrock-agents-cdk

# Install CDK dependencies
npm install -g aws-cdk
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Deploy to AWS
cdk bootstrap --region eu-west-1
cdk deploy --region eu-west-1
```

### 2. Run Local AgentCore Runtime

```bash
# Setup environment
cd bedrock-agents-cdk
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements_streamlit.txt

# Start AgentCore Runtime
python thrads_agentcore.py
```

**AgentCore will start on:** `http://127.0.0.1:8080`
- Health check: `http://127.0.0.1:8080/ping`
- Agent endpoint: `http://127.0.0.1:8080/invocations`

### 3. Launch Streamlit Frontend

```bash
# In a new terminal
cd bedrock-agents-cdk
source venv/bin/activate
streamlit run streamlit_app.py
```

**Streamlit will open:** `http://localhost:8501`

## 🧪 Testing the System

### Quick Test Examples:

1. **Find SaaS Prospects**: "Find trending products on ProductHunt for SaaS companies and generate email copy"
2. **EdTech Campaign**: "Create an email campaign for EduTech Pro targeting college students"
3. **Trend Analysis**: "Get trending topics from YouTube and Twitter, then score their relevance for B2B marketing"

### Manual API Testing:

```bash
# Test AgentCore directly
curl -X POST http://127.0.0.1:8080/invocations \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Find trending products on ProductHunt for SaaS companies"}'
```

## 🛠️ System Components

### Agents & Tools

| Agent | Tools | Purpose |
|-------|-------|----------|
| **Trend Agent** | `product_hunt_discover`, `get_youtube_trends`, `get_twitter_trends`, `google_trends_fetch`, `save_prospects`, `save_trend_data` | Discover prospects and collect trends |
| **Trend Scorer** | `score_trend_relevance`, `validate_trend_authenticity`, `rank_trends` | Score and validate trends |
| **Copy Generator** | `generate_prospect_email`, `create_thrads_pitch`, `save_email_copy` | Generate personalized emails |
| **Search Agent** | `internet_search` | Web search capabilities |
| **Campaign Orchestrator** | `generate_campaign` | Coordinate multi-agent workflows |

### Configuration

All settings centralized in `config.py`:
- **Model**: `eu.anthropic.claude-3-7-sonnet-20250219-v1:0`
- **Region**: `eu-west-1`
- **Tables**: DynamoDB for trends, prospects, campaigns
- **Storage**: S3 for brand knowledge base

## 📊 Frontend Features

**Streamlit Interface**:
- **AgentCore Status**: Real-time health monitoring
- **Preset Prompts**: Quick start examples
- **Execution Trail**: Visual agent/tool usage tracking
- **Response Display**: Clean output with debug view
- **Error Handling**: Comprehensive error reporting

## 🔧 Development

### Project Structure
```
bedrock-agents-cdk/
├── thrads_agentcore.py          # Main AgentCore Runtime
├── streamlit_app.py             # Frontend interface
├── config.py                    # Centralized configuration
├── lambda/                      # Agent implementations
│   ├── trend_acquisition_agent/ # Prospect & trend collection
│   ├── trend_scoring_agent/     # AI-powered scoring
│   ├── copy_generation_agent/   # Email generation
│   ├── search_agent/           # Web search
│   └── campaign_orchestrator/   # Workflow coordination
├── bedrock_agents_cdk_stack.py  # AWS infrastructure
└── requirements.txt             # Dependencies
```

### Environment Variables
```bash
# Optional API keys for enhanced functionality
export TWITTER_BEARER_TOKEN="your_token"
export YOUTUBE_API_KEY="your_key"
export PRODUCTHUNT_API_KEY="your_key"
```

## 📚 Documentation

- [PROTOTYPE_ARCHITECTURE.md](PROTOTYPE_ARCHITECTURE.md) - Detailed system architecture

---

**Built with Amazon Bedrock AgentCore Runtime + Strands Agents**