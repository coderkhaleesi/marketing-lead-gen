# Thrads.ai - Prototype Architecture

## 🎯 Prototype Goal
**Prove AI Value**: Demonstrate to Thrads marketing team how AI can generate better email copy for prospect conversion using real-time trend analysis and automated brand discovery.

## 🏢 Thrads Business Model Context

**Two Customer Types**:
1. **Publishers** (e.g., Fuego.io - mobile commerce platform for Shopify brands)
   - Display ads on their platforms
   - Need engaging ad copy that converts
   - Benefit from trend-aware messaging

2. **Advertisers** (e.g., DJI - drone manufacturer)
   - Create ads for publisher platforms
   - Need compelling copy that stands out
   - Want to leverage trending topics for relevance

**Our AI Solution**: Generate trend-powered email copy that works for both customer types by discovering real brands from ProductHunt and understanding current social trends.

## 🏗️ Architecture Overview

```mermaid
flowchart TD
    %% User Interface Layer
    UI["🖥️ Streamlit App<br/>Brand Selection + Type + Results"]
    
    %% AgentCore Runtime - Central Hub
    ORCHESTRATOR["🎯 Campaign Orchestrator<br/>(Strands Agent)"]
    
    %% Specialized Agents in Horizontal Layout
    DISCOVERY["🔍 Brand Discovery<br/>(Strands Agent)"]
    COLLECTOR["📈 Trend Collector<br/>(Strands Agent)"]
    MATCHER["🎯 Brand Matcher<br/>(Strands Agent)"]
    GENERATOR["✍️ Copy Generator<br/>(Strands Agent)"]
    
    %% Agent Tools - Organized by Function
    PH_SEARCH["🚀 ProductHunt Search<br/>@tool search_producthunt_publishers"]
    PH_DETAILS["📋 ProductHunt Details<br/>@tool get_product_details"]
    PH_CLASSIFY["🏷️ Brand Classifier<br/>@tool classify_brand_type"]
    
    YT_TOOL["🎥 YouTube Tool<br/>@tool get_youtube_trends"]
    TW_TOOL["🐦 Twitter Tool<br/>@tool get_twitter_trends"]
    DDG_TOOL["🦆 DuckDuckGo Tool<br/>@tool validate_with_duckduckgo"]
    PT_TOOL["📊 PyTrends Tool<br/>@tool validate_with_google_trends"]
    
    BRAND_TOOL["🏢 Brand Tool<br/>@tool get_brand_profile"]
    ALIGN_TOOL["🎯 Alignment Tool<br/>@tool calculate_brand_trend_alignment"]
    
    PUB_EMAIL["📧 Publisher Email<br/>@tool generate_publisher_email_copy"]
    ADV_EMAIL["📨 Advertiser Email<br/>@tool generate_advertiser_email_copy"]
    HOOK_TOOL["🎣 Hook Tool<br/>@tool create_trend_hook"]
    
    %% Data Layer
    DDB["🗄️ DynamoDB<br/>Caching & Results"]
    S3["📦 S3<br/>Brand Database"]
    
    %% External Services
    PRODUCTHUNT["🚀 ProductHunt API"]
    YOUTUBE["🎥 YouTube API v3"]
    TWITTER["🐦 Twitter API v1.1"]
    DUCKDUCKGO["🦆 DuckDuckGo"]
    PYTRENDS["📊 PyTrends"]
    BEDROCK["🧠 Amazon Bedrock<br/>Claude 3.7 Sonnet"]
    
    %% Main Flow
    UI --> ORCHESTRATOR
    
    %% Agent Coordination
    ORCHESTRATOR --> DISCOVERY
    ORCHESTRATOR --> COLLECTOR
    ORCHESTRATOR --> MATCHER
    ORCHESTRATOR --> GENERATOR
    
    %% Agent-Tool Relationships
    DISCOVERY --> PH_SEARCH
    DISCOVERY --> PH_DETAILS
    DISCOVERY --> PH_CLASSIFY
    
    COLLECTOR --> YT_TOOL
    COLLECTOR --> TW_TOOL
    COLLECTOR --> DDG_TOOL
    COLLECTOR --> PT_TOOL
    
    MATCHER --> BRAND_TOOL
    MATCHER --> ALIGN_TOOL
    
    GENERATOR --> PUB_EMAIL
    GENERATOR --> ADV_EMAIL
    GENERATOR --> HOOK_TOOL
    
    %% Tool-API Connections
    PH_SEARCH --> PRODUCTHUNT
    PH_DETAILS --> PRODUCTHUNT
    YT_TOOL --> YOUTUBE
    TW_TOOL --> TWITTER
    DDG_TOOL --> DUCKDUCKGO
    PT_TOOL --> PYTRENDS
    
    %% Data Connections
    DISCOVERY --> S3
    BRAND_TOOL --> S3
    ORCHESTRATOR --> DDB
    DISCOVERY --> DDB
    COLLECTOR --> DDB
    MATCHER --> DDB
    GENERATOR --> DDB
    
    %% AI Model Connections
    ORCHESTRATOR --> BEDROCK
    DISCOVERY --> BEDROCK
    COLLECTOR --> BEDROCK
    MATCHER --> BEDROCK
    GENERATOR --> BEDROCK
    
    %% Styling
    classDef ui fill:#E3F2FD,stroke:#1976D2,stroke-width:3px,color:#000
    classDef orchestrator fill:#FFF3E0,stroke:#F57C00,stroke-width:3px,color:#000
    classDef agent fill:#E8F5E8,stroke:#388E3C,stroke-width:2px,color:#000
    classDef tool fill:#F3E5F5,stroke:#7B1FA2,stroke-width:2px,color:#000
    classDef data fill:#FFF8E1,stroke:#FBC02D,stroke-width:2px,color:#000
    classDef external fill:#FFEBEE,stroke:#D32F2F,stroke-width:2px,color:#000
    classDef ai fill:#E1F5FE,stroke:#0288D1,stroke-width:3px,color:#000
    
    class UI ui
    class ORCHESTRATOR orchestrator
    class DISCOVERY,COLLECTOR,MATCHER,GENERATOR agent
    class PH_SEARCH,PH_DETAILS,PH_CLASSIFY,YT_TOOL,TW_TOOL,DDG_TOOL,PT_TOOL,BRAND_TOOL,ALIGN_TOOL,PUB_EMAIL,ADV_EMAIL,HOOK_TOOL tool
    class DDB,S3 data
    class PRODUCTHUNT,YOUTUBE,TWITTER,DUCKDUCKGO,PYTRENDS external
    class BEDROCK ai
```

## 🤖 Agent & Tool Specifications

| Agent | Purpose | Tools | Model |
|-------|---------|-------|-------|
| **🎯 Campaign Orchestrator** | Main coordinator | None (orchestrates others) | Claude 3.7 Sonnet |
| **🔍 Brand Discovery** | Discover real brands from ProductHunt | `search_producthunt_publishers()`, `get_product_details()`, `classify_brand_type()` | Claude 3.7 Sonnet |
| **📈 Trend Collector** | Collect & validate trending content | `get_youtube_trends()`, `get_twitter_trends()`, `validate_with_duckduckgo()`, `validate_with_google_trends()` | Claude 3.7 Sonnet |
| **🎯 Brand Matcher** | Match trends with brands | `get_brand_profile()`, `calculate_brand_trend_alignment()` | Claude 3.7 Sonnet |
| **✍️ Copy Generator** | Generate customer-specific email copy | `generate_publisher_email_copy()`, `generate_advertiser_email_copy()`, `create_trend_hook()` | Claude 3.7 Sonnet |

## 📁 Project Structure

```
thrads-prototype/
├── infrastructure/                # Python Infrastructure (Python 3.13)
│   ├── agentcore_setup.py        # AgentCore Runtime setup
│   ├── aws_resources.py          # DynamoDB + S3 setup
│   └── deployment.py             # Deployment scripts
├── agents/                        # Strands Agents (Python 3.13)
│   ├── campaign_orchestrator.py
│   ├── brand_discovery.py
│   ├── trend_collector.py
│   ├── brand_matcher.py
│   └── copy_generator.py
├── tools/                         # Agent Tools (@tool) (Python 3.13)
│   ├── discovery_tools.py        # ProductHunt API
│   ├── collection_tools.py       # YouTube + Twitter
│   ├── validation_tools.py       # DuckDuckGo + PyTrends
│   ├── matching_tools.py         # Brand lookup + alignment
│   └── generation_tools.py       # Publisher/Advertiser email copy
├── streamlit_app/                 # Streamlit Interface (Python 3.13)
│   ├── app.py
│   ├── components/
│   └── utils/
├── data/                          # Sample Data
│   └── brands/
│       ├── publishers.json        # Publisher brands from ProductHunt
│       ├── advertisers.json       # Advertiser brands from ProductHunt
│       └── target_brands.json     # Combined brand database
├── runtime/                       # AgentCore Runtime (Python 3.13)
│   ├── app.py                     # Runtime entrypoints
│   ├── handlers.py                # Agent handlers
│   └── agentcore_client.py        # AgentCore Python client
├── requirements.txt               # Python 3.13 dependencies
└── pyproject.toml                 # Python 3.13 project config
```

## 🔄 Detailed Agent Workflow

```mermaid
sequenceDiagram
    participant User as 👤 Marketing Manager
    participant UI as 🖥️ Streamlit
    participant AC as ⚡ AgentCore Runtime
    participant Orch as 🎯 Campaign Orchestrator
    participant Discovery as 🔍 Brand Discovery
    participant Collector as 📈 Trend Collector
    participant Matcher as 🎯 Brand Matcher
    participant Generator as ✍️ Copy Generator
    participant PH as 🚀 ProductHunt API
    participant YT as 🎥 YouTube API
    participant TW as 🐦 Twitter API
    participant DDG as 🦆 DuckDuckGo
    participant PT as 📊 PyTrends
    participant S3 as 📦 S3
    participant DDB as 🗄️ DynamoDB

    Note over User,DDB: Campaign Generation Workflow
    
    User->>UI: Select brand type (Publisher/Advertiser) + campaign goal + region
    UI->>AC: POST /generate-campaign {brand_type, goal, region}
    AC->>Orch: Invoke Campaign Orchestrator
    
    Note over Orch,S3: Step 1: Brand Discovery
    Orch->>Discovery: @tool call_brand_discovery(brand_type, search_query)
    Discovery->>PH: search_producthunt_publishers("conversational AI")
    PH-->>Discovery: Return 20+ AI platform products
    Discovery->>PH: get_product_details(product_ids)
    PH-->>Discovery: Detailed brand profiles
    Discovery->>Discovery: classify_brand_type(products)
    Discovery->>S3: Store publishers.json + advertisers.json
    Discovery-->>Orch: Return classified brands {publishers: [...], advertisers: [...]}
    
    Note over Orch,PT: Step 2: Trend Collection & Validation
    Orch->>Collector: @tool call_trend_collector(region, brand_industry)
    Collector->>YT: get_youtube_trends(category_id="28", region="US")
    YT-->>Collector: Trending tech videos
    Collector->>TW: get_twitter_trends(woeid=23424977)
    TW-->>Collector: Trending hashtags
    Collector->>DDG: validate_with_duckduckgo(trend_keywords)
    DDG-->>Collector: Validation search results
    Collector->>PT: validate_with_google_trends(trend_keywords)
    PT-->>Collector: Search volume data
    Collector->>DDB: Cache validated trends with scores
    Collector-->>Orch: Return validated trends {trends: [...], scores: [...]}
    
    Note over Orch,S3: Step 3: Brand-Trend Matching
    Orch->>Matcher: @tool call_brand_matcher(brand_name, brand_type, trends)
    Matcher->>S3: get_brand_profile(selected_brand, brand_type)
    S3-->>Matcher: Brand profile with keywords + target_audience
    Matcher->>Matcher: calculate_brand_trend_alignment(brand, trends, customer_perspective)
    Matcher->>DDB: Store brand matches with alignment scores
    Matcher-->>Orch: Return top matches {matches: [...], alignment_scores: [...]}
    
    Note over Orch,DDB: Step 4: Copy Generation
    Orch->>Generator: @tool call_copy_generator(brand_matches, goal, customer_perspective)
    alt Publisher Brand
        Generator->>Generator: generate_publisher_email_copy(brand_profile, trends, goal)
        Note right of Generator: Platform growth messaging<br/>App download focus<br/>Developer audience
    else Advertiser Brand
        Generator->>Generator: generate_advertiser_email_copy(brand_profile, trends, goal)
        Note right of Generator: Product benefit messaging<br/>Purchase conversion focus<br/>End user audience
    end
    Generator->>Generator: create_trend_hook(top_trend, brand, customer_perspective)
    Generator->>DDB: Store generated copy variations
    Generator-->>Orch: Return email copy {subject_lines: [...], body_content: [...], variations: [...]}
    
    Note over Orch,UI: Step 5: Results Compilation
    Orch->>DDB: Store complete campaign results
    Orch-->>AC: Return campaign {brands, trends, matches, copy}
    AC-->>UI: Campaign generation complete
    UI->>UI: Display results in tabs (Trends, Matches, Copy)
    UI-->>User: Show campaign with export options
    
    Note over User,DDB: Success Metrics
    Note right of User: ✅ Real brands discovered<br/>✅ Trends validated<br/>✅ Customer-specific copy<br/>✅ <60 second generation
```

## 🎯 Prototype Value Demonstration

### **Demo Interface Input**: 

**Campaign Manager Selects**:
1. **Brand Type**: Publisher ∨ Advertiser (dropdown)
2. **Brand Discovery**: Auto-discover from ProductHunt ∨ Select existing
3. **Campaign Goal**: Drive App Downloads ∨ Product Launch
4. **Region**: US, UK, Global (for trend localization)
5. **Target Audience**: Auto-populated based on brand type

**Publisher Example**: ProductHunt AI Platform → Developer Tool Trends → Software Developers
**Advertiser Example**: ProductHunt Consumer App → Lifestyle Trends → End Users

### **AI Process** (Brand Type Aware):
1. **Brand Discovery**: 
   - **Publishers**: Discover developer tools, AI platforms, SaaS platforms from ProductHunt
   - **Advertisers**: Discover consumer apps, productivity tools, lifestyle products from ProductHunt
2. **Trend Collection & Validation**: 
   - **Publisher**: Mobile commerce, e-commerce, app trends
   - **Advertiser**: Product-specific trends (drones, tech, etc.)
   - Verify authenticity with DuckDuckGo + PyTrends
3. **Brand Matching**: Align trends with brand values + customer type context
4. **Copy Generation**: Create type-specific email copy with relevant hooks

### **Output Examples**:

**For ProductHunt AI Platform (Publisher)**:
- **Subject**: "Turn AI Hype Into Developer Platform Revenue"
- **Body**: "The conversational AI trend is exploding - platforms with developer APIs see 5x higher adoption..."

**For ProductHunt Fitness App (Advertiser)**:
- **Subject**: "Capture the Viral Fitness Challenge Everyone's Doing"
- **Body**: "Users are obsessed with the latest workout trends - here's the app that's driving engagement..."

### **Value Proof**:
- **Before**: Generic email copy with low engagement + manual brand research
- **After**: Trend-aware copy with real ProductHunt brands + predicted 25%+ improvement
- **Demonstration**: Clear ROI for AI-powered marketing with automated brand discovery across Thrads' entire customer base

### **ProductHunt Integration Benefits**:
- **Real Brand Data**: Discovers actual publishers and advertisers from ProductHunt
- **Current Market**: Always up-to-date brand information
- **Relevant Targeting**: Brands similar to Thrad.ai's conversational AI market
- **Scalable Discovery**: Unlimited brand discovery vs manual curation