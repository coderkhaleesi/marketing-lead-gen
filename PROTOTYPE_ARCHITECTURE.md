# Thrads.ai - Prototype Architecture

## 🎯 Prototype Goal
**Generate Prospect Email Copy**: Help Thrads marketing team create compelling email copy for ProductHunt prospects by leveraging real-time social media trends and AI-powered content generation.

## 🏢 Thrads Business Model Context

**Two Customer Types**:
1. **Publishers** (e.g., Fuego.io - mobile commerce platform for Shopify brands)
   - Need to monetize their platforms with relevant ads
   - Want trend-aware advertising that converts
   - Thrads helps them leverage trending content for ad revenue

2. **Advertisers** (e.g., DJI - drone manufacturer)
   - Need compelling ads that stand out on publisher platforms
   - Want to capitalize on viral trends for brand awareness
   - Thrads helps them create trend-powered advertising campaigns

**Our AI Solution**: Discover prospects from ProductHunt → Collect applicable social trends → Validate trends → Generate personalized email copy showing how Thrads can help them leverage trends for their advertising/monetization goals.

## 🏗️ Architecture Overview

```mermaid
flowchart TB
    %% Top Layer - User Interface
    UI["🖥️ Streamlit App<br/>Campaign Generator"]
    
    %% Second Layer - Runtime
    RUNTIME["⚡ AgentCore Runtime<br/>thrads_swarm_runtime.py<br/>Port 8080"]
    
    %% Third Layer - Swarm Agents
    subgraph SWARM ["🐝 Strands Swarm Multi-Agent System"]
        direction LR
        RESEARCHER["📊 Trend Researcher<br/>6 tools"]
        SCORER["🎯 Trend Scorer<br/>3 tools"]
        WRITER["✍️ Copy Writer<br/>3 tools"]
        SEARCH["🔍 Search Specialist<br/>1 tool"]
    end
    
    %% Fourth Layer - Tools (Grouped by Agent)
    subgraph RESEARCH_TOOLS ["Trend Research Tools"]
        PH_TOOL["🚀 product_hunt_discover"]
        YT_TOOL["🎥 get_youtube_trends"]
        TW_TOOL["🐦 get_twitter_trends"]
        GT_TOOL["📊 google_trends_fetch"]
        SAVE_PROSPECT["💾 save_prospects"]
        SAVE_TREND["💾 save_trend_data"]
    end
    
    subgraph SCORE_TOOLS ["Trend Scoring Tools"]
        SCORE_TOOL["🎯 score_trend_relevance"]
        VALIDATE_TOOL["✅ validate_trend_authenticity"]
        RANK_TOOL["📊 rank_trends"]
    end
    
    subgraph WRITE_TOOLS ["Email Generation Tools"]
        EMAIL_TOOL["📧 generate_prospect_email"]
        PITCH_TOOL["🎯 create_thrads_pitch"]
        SAVE_EMAIL["💾 save_email_copy"]
    end
    
    subgraph SEARCH_TOOLS ["Search Tools"]
        SEARCH_TOOL["🌐 internet_search"]
    end
    
    %% Fifth Layer - External Services
    subgraph APIS ["External APIs"]
        direction TB
        PRODUCTHUNT["🚀 ProductHunt GraphQL"]
        YOUTUBE["🎥 YouTube Data API v3"]
        TWITTER["🐦 Twitter API v1.1"]
        PYTRENDS["📊 Google Trends (PyTrends)"]
        DUCKDUCKGO["🦆 DuckDuckGo Search"]
    end
    
    %% Fifth Layer - AWS Services
    subgraph AWS ["AWS Services"]
        direction TB
        BEDROCK["🧠 Amazon Bedrock<br/>Claude 3.7 Sonnet<br/>eu-west-1"]
        DDB["🗄️ DynamoDB<br/>Trends & Prospects"]
        S3["📦 S3<br/>Brand Knowledge"]
    end
    
    %% Main Flow
    UI --> RUNTIME
    RUNTIME --> SWARM
    
    %% Agent to Tools
    RESEARCHER --> RESEARCH_TOOLS
    SCORER --> SCORE_TOOLS
    WRITER --> WRITE_TOOLS
    SEARCH --> SEARCH_TOOLS
    
    %% Tools to External APIs
    PH_TOOL --> PRODUCTHUNT
    YT_TOOL --> YOUTUBE
    TW_TOOL --> TWITTER
    GT_TOOL --> PYTRENDS
    SEARCH_TOOL --> DUCKDUCKGO
    
    %% Tools to AWS Services
    SAVE_PROSPECT --> DDB
    SAVE_TREND --> DDB
    SAVE_EMAIL --> DDB
    
    %% AI Connections
    SWARM --> BEDROCK
    SCORE_TOOL --> BEDROCK
    VALIDATE_TOOL --> BEDROCK
    EMAIL_TOOL --> BEDROCK
    PITCH_TOOL --> BEDROCK
    
    %% Styling
    classDef ui fill:#E3F2FD,stroke:#1976D2,stroke-width:3px,color:#000
    classDef runtime fill:#FFF3E0,stroke:#F57C00,stroke-width:3px,color:#000
    classDef agent fill:#E8F5E8,stroke:#388E3C,stroke-width:2px,color:#000
    classDef tool fill:#F3E5F5,stroke:#7B1FA2,stroke-width:1px,color:#000
    classDef data fill:#FFF8E1,stroke:#FBC02D,stroke-width:2px,color:#000
    classDef external fill:#FFEBEE,stroke:#D32F2F,stroke-width:2px,color:#000
    classDef ai fill:#E1F5FE,stroke:#0288D1,stroke-width:3px,color:#000
    
    class UI ui
    class RUNTIME runtime
    class RESEARCHER,SCORER,WRITER,SEARCH agent
    class PH_TOOL,YT_TOOL,TW_TOOL,GT_TOOL,SAVE_PROSPECT,SAVE_TREND,SCORE_TOOL,VALIDATE_TOOL,RANK_TOOL,EMAIL_TOOL,PITCH_TOOL,SAVE_EMAIL,SEARCH_TOOL tool
    class DDB,S3 data
    class PRODUCTHUNT,YOUTUBE,TWITTER,PYTRENDS,DUCKDUCKGO external
    class BEDROCK ai
```

## 🐝 Swarm Multi-Agent Implementation

**Runtime**: Amazon Bedrock AgentCore with Strands Swarm Multi-Agent Pattern
**Model**: `eu.anthropic.claude-3-7-sonnet-20250219-v1:0` (eu-west-1)
**Architecture**: 4 specialized agents with autonomous handoffs

### Agent Specializations

| Agent | Tools | Purpose | Handoff Criteria |
|-------|-------|---------|------------------|
| **Trend Researcher** | `product_hunt_discover`, `get_youtube_trends`, `get_twitter_trends`, `google_trends_fetch`, `save_prospects`, `save_trend_data` | Discover prospects and collect trends | When trends are collected and validated |
| **Trend Scorer** | `score_trend_relevance`, `validate_trend_authenticity`, `rank_trends` | Score and validate trends | When trends are scored and ranked |
| **Copy Writer** | `generate_prospect_email`, `create_thrads_pitch`, `save_email_copy` | Generate personalized emails | When email copy is generated |
| **Search Specialist** | `internet_search` | Web search capabilities | When additional research is needed |

### Swarm Configuration

```python
# Development Configuration
max_handoffs: 15
max_iterations: 20
execution_timeout: 1200.0  # 20 minutes
node_timeout: 300.0        # 5 minutes per agent
repetitive_handoff_detection_window: 8
repetitive_handoff_min_unique_agents: 3
```

## 📁 Project Structure

```
thrads/
├── bedrock-agents-cdk/              # Main implementation directory
│   ├── thrads_swarm_runtime.py      # Swarm AgentCore Runtime (main entry point)
│   ├── streamlit_app.py             # Streamlit frontend interface
│   ├── config.py                    # Centralized configuration (gitignored)
│   ├── config.example.py            # Example configuration
│   ├── swarm_config.py              # Swarm-specific configuration
│   ├── swarm_agents/                # Swarm agent implementations
│   │   ├── __init__.py
│   │   ├── trend_researcher.py      # Prospect & trend collection agent
│   │   ├── trend_scorer.py          # AI-powered trend scoring agent
│   │   ├── copy_writer.py           # Email generation agent
│   │   └── search_specialist.py     # Web search agent
│   ├── lambda/                      # Agent tool implementations
│   │   ├── trend_acquisition_agent/ # Trend collection tools
│   │   ├── trend_scoring_agent/     # Scoring tools
│   │   ├── copy_generation_agent/   # Email generation tools
│   │   └── search_agent/            # Search tools
│   ├── bedrock_agents_cdk/          # AWS CDK infrastructure
│   │   └── bedrock_agents_cdk_stack.py
│   ├── requirements.txt             # Python dependencies
│   ├── requirements_streamlit.txt   # Streamlit dependencies
│   └── archive_for_deletion/        # Unused code (gitignored)
├── .amazonq/                        # Amazon Q development rules
├── README.md                        # Project documentation
└── PROTOTYPE_ARCHITECTURE.md        # This file
```

## 🔄 Swarm Agent Collaboration Sequence

```mermaid
sequenceDiagram
    participant User as 👤 Marketing Manager
    participant UI as 🖥️ Streamlit
    participant Runtime as ⚡ Swarm Runtime
    participant Researcher as 📊 Trend Researcher
    participant Scorer as 🎯 Trend Scorer
    participant Writer as ✍️ Copy Writer
    participant Search as 🔍 Search Specialist
    participant PH as 🚀 ProductHunt API
    participant YT as 🎥 YouTube API
    participant TW as 🐦 Twitter API
    participant PT as 📊 PyTrends
    participant Bedrock as 🧠 Claude 3.7
    participant DDB as 🗄️ DynamoDB

    Note over User,DDB: Autonomous Swarm Collaboration
    
    User->>UI: Select customer type + industry + prospects count
    UI->>Runtime: POST /invocations {campaign_request}
    Runtime->>Researcher: Start swarm with trend research
    
    Note over Researcher,PH: Phase 1: Prospect Discovery & Trend Collection
    Researcher->>PH: product_hunt_discover(customer_type, category)
    PH-->>Researcher: Return real prospects (Snowglobe, Macaron AI, etc.)
    Researcher->>YT: get_youtube_trends(prospect_category, region)
    YT-->>Researcher: Trending videos in prospect's industry
    Researcher->>TW: get_twitter_trends(prospect_location)
    TW-->>Researcher: Local trending hashtags and topics
    Researcher->>PT: google_trends_fetch(trend_keywords)
    PT-->>Researcher: Search volume validation
    Researcher->>DDB: save_prospects() + save_trend_data()
    
    Note over Researcher,Scorer: Autonomous Handoff #1
    Researcher->>Scorer: Handoff with collected trends and prospects
    
    Note over Scorer,Bedrock: Phase 2: AI-Powered Trend Scoring
    Scorer->>Bedrock: score_trend_relevance(trends, prospect_data)
    Bedrock-->>Scorer: Relevance scores (0-100)
    Scorer->>Bedrock: validate_trend_authenticity(trends)
    Bedrock-->>Scorer: Authenticity validation
    Scorer->>Scorer: rank_trends(scored_trends)
    
    Note over Scorer,Writer: Autonomous Handoff #2
    Scorer->>Writer: Handoff with ranked trends and prospect data
    
    Note over Writer,Bedrock: Phase 3: Personalized Email Generation
    Writer->>Bedrock: generate_prospect_email(prospect, top_trends)
    Bedrock-->>Writer: Personalized email copy
    Writer->>Bedrock: create_thrads_pitch(prospect_type, trends)
    Bedrock-->>Writer: Thrads value proposition
    Writer->>DDB: save_email_copy(generated_emails)
    
    Note over Writer,Search: Optional Handoff (if needed)
    alt Additional Research Needed
        Writer->>Search: Handoff for market research
        Search->>Search: internet_search(competitor_analysis)
        Search-->>Writer: Additional context
    end
    
    Note over Writer,Runtime: Swarm Completion
    Writer->>Runtime: Complete swarm task with results
    Runtime->>UI: Return swarm results + metadata
    UI-->>User: Display email copy + execution trail
    
    Note over User,DDB: Success Metrics
    Note right of Runtime: Agents Used: [trend_researcher, trend_scorer, copy_writer]
    Note right of Runtime: Total Handoffs: 2-3
    Note right of Runtime: Execution Time: 30-60 seconds
    Note right of Runtime: Status: COMPLETED
```

## 🚀 Deployment & Execution

### Local Development
```bash
# Terminal 1: Start Swarm Runtime
python thrads_swarm_runtime.py  # Port 8080

# Terminal 2: Start Frontend
streamlit run streamlit_app.py  # Port 8501
```

### AWS Infrastructure (Optional)
```bash
# Deploy DynamoDB tables, S3 bucket, IAM roles
cdk deploy --region eu-west-1
```

### API Integration
- **ProductHunt**: GraphQL API with Bearer token authentication
- **YouTube**: Data API v3 with API key
- **Twitter**: API v1.1 with Bearer token
- **Google Trends**: PyTrends library (no API key required)
- **DuckDuckGo**: Direct search API (no authentication)

## 🎯 Success Metrics

### Technical Metrics
- **Agent Collaboration**: 2-4 autonomous handoffs per campaign
- **API Integration**: Real data from 5 external APIs
- **Response Time**: 30-90 seconds for complete campaign
- **Success Rate**: >90% successful swarm completions

### Business Metrics
- **Prospect Quality**: Real ProductHunt companies with valid websites
- **Trend Relevance**: AI-scored trends (>70 relevance score)
- **Email Personalization**: Company-specific value propositions
- **Campaign Completeness**: Subject line + body + call-to-action

---

**Built with Amazon Bedrock AgentCore Runtime + Strands Swarm Multi-Agent Pattern**