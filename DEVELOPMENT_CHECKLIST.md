# Thrads.ai Prototype - Development Action Items

## 🎯 Project Goal
Build a Streamlit prototype to demonstrate AI-powered email copy generation using real-time trend analysis for Thrads marketing team.

## 📋 Action Items for Prototype Development

### 1. Python 3.13 Infrastructure Setup
**User Story**: As a remote team, I need Python 3.13 infrastructure for AgentCore and all components.

**Action Items**:
1.1. [ ] Set up Python 3.13 virtual environment
1.2. [ ] Create infrastructure/agentcore_setup.py for AgentCore Runtime
1.3. [ ] Create infrastructure/aws_resources.py for DynamoDB + S3 setup
1.4. [ ] Create infrastructure/deployment.py for Python-based deployment
1.5. [ ] Create pyproject.toml with Python 3.13 configuration
1.6. [ ] Create requirements.txt with Python 3.13 compatible packages
1.7. [ ] Test Python 3.13 environment setup

**Success Criteria**: Python 3.13 environment working, infrastructure scripts functional

### 2. Brand Discovery Agent with ProductHunt API
**User Story**: As a remote team, I need to discover real publisher and advertiser brands using ProductHunt API.

**Action Items**:
2.1. [ ] Create tools/discovery_tools.py (Python 3.13)
2.2. [ ] Implement `@tool search_producthunt_publishers(query)` for platform/developer tools
2.3. [ ] Implement `@tool search_producthunt_advertisers(query)` for consumer products
2.4. [ ] Implement `@tool get_product_details(product_id)` for brand profiles
2.5. [ ] Create agents/brand_discovery.py with Strands Agent (Python 3.13)
2.6. [ ] Configure Brand Discovery Agent with ProductHunt tools
2.7. [ ] Add system prompt for brand classification (publisher vs advertiser)
2.8. [ ] Search for conversational AI and developer tools (publishers)
2.9. [ ] Search for consumer products and services (advertisers)
2.10. [ ] Generate brand profiles with ProductHunt data
2.11. [ ] Test ProductHunt API integration

**Success Criteria**: ProductHunt API working, brands classified correctly, real brand data collected

### 3. AWS S3 Brand Database Setup with Real Data
**User Story**: As a remote team, I need centralized brand data from ProductHunt accessible from AWS.

**Action Items**:
2.1. [ ] Create S3 bucket `thrads-brand-database` in us-east-1
2.2. [ ] Use Brand Discovery Agent to collect 10+ publisher brands:
   - Focus on: developer tools, AI platforms, SaaS platforms, API services
   - Include brands similar to Thrad.ai (conversational AI)
2.3. [ ] Use Brand Discovery Agent to collect 10+ advertiser brands:
   - Focus on: consumer apps, e-commerce, productivity tools, lifestyle products
2.4. [ ] Generate brand profiles with fields: name, type, industry, target_audience, keywords, customer_perspective, campaign_goals, producthunt_url, description
2.5. [ ] Create publishers.json from discovered publisher brands
2.6. [ ] Create advertisers.json from discovered advertiser brands
2.7. [ ] Upload JSON files to S3 bucket
2.8. [ ] Configure S3 bucket policy for team access
2.9. [ ] Test S3 data loading with boto3

**Success Criteria**: S3 bucket accessible, real ProductHunt brand data loads correctly, 20+ total brands

### 4. Basic Streamlit Interface with AWS Integration (Python 3.13)
**User Story**: As a marketing manager, I need a simple interface that works with AWS data.

**Action Items**:
3.1. [ ] Create streamlit_app/app.py with basic structure (Python 3.13)
3.2. [ ] Add AWS credentials configuration (use thrad-dev profile)
2.3. [ ] Add brand type selection radio buttons (Publisher/Advertiser)
2.4. [ ] Add brand selection dropdown (filtered by type from S3)
2.5. [ ] Add campaign goal selection (context-aware):
   - Publisher goals: App Downloads, Platform Engagement, Revenue Growth
   - Advertiser goals: Product Launch, Brand Awareness, Purchase Conversion
2.6. [ ] Add region selection dropdown (US, UK, Global)
2.7. [ ] Create "Generate Campaign" button
2.8. [ ] Add results display area with tabs
2.9. [ ] Test S3 integration in Streamlit

**Success Criteria**: Interface loads, S3 data populates dropdowns, form validation works

### 5. Collection & Validation Tools Development (Python 3.13)
**User Story**: As the Trend Collector Agent, I need tools to fetch and validate trends.

**Action Items**:
5.1. [ ] Create tools/collection_tools.py (Python 3.13)
5.2. [ ] Implement `@tool get_youtube_trends(category_id, region)` with YouTube Data API v3
3.3. [ ] Implement `@tool get_twitter_trends(woeid)` with Twitter API v1.1
3.4. [ ] Create tools/validation_tools.py
3.5. [ ] Implement `@tool validate_with_duckduckgo(keyword)` using duckduckgo-search
3.6. [ ] Implement `@tool validate_with_google_trends(keyword)` using pytrends
3.7. [ ] Add error handling and API fallbacks
3.8. [ ] Add S3 caching with TTL metadata
3.9. [ ] Test all tools with real API calls
3.10. [ ] Create API key configuration in environment

**Success Criteria**: All 4 tools return data, error handling works, S3 caching functional

### 6. Brand Matching Tools with Customer Perspective (Python 3.13)
**User Story**: As the Brand Matcher Agent, I need tools to match trends with brands considering their customer type.

**Action Items**:
6.1. [ ] Create tools/matching_tools.py (Python 3.13)
6.2. [ ] Implement `@tool get_brand_profile(brand_name, brand_type)` with S3 lookup
4.3. [ ] Implement `@tool calculate_brand_trend_alignment(brand, trend, customer_perspective)`
4.4. [ ] Add publisher-specific matching algorithm:
   - Platform engagement keywords
   - App download relevance
   - Revenue growth indicators
4.5. [ ] Add advertiser-specific matching algorithm:
   - Product relevance keywords
   - Purchase intent signals
   - Brand awareness metrics
4.6. [ ] Create keyword matching with customer context weighting
4.7. [ ] Return alignment scores (0-1 scale) with reasoning
4.8. [ ] Test matching accuracy with sample brands

**Success Criteria**: Brand profiles load from S3, alignment scores calculated correctly, customer perspective affects matching

### 7. Copy Generation Tools with Customer Perspective (Python 3.13)
**User Story**: As the Copy Generator Agent, I need tools to create customer-specific email copy.

**Action Items**:
7.1. [ ] Create tools/generation_tools.py (Python 3.13)
7.2. [ ] Implement `@tool generate_publisher_email_copy(brand_profile, trends, goal)`
5.3. [ ] Implement `@tool generate_advertiser_email_copy(brand_profile, trends, goal)`
5.4. [ ] Implement `@tool create_trend_hook(trend, brand, customer_perspective)`
5.5. [ ] Add publisher-focused copy templates:
   - Platform growth messaging
   - Engagement optimization
   - Revenue increase focus
5.6. [ ] Add advertiser-focused copy templates:
   - Product benefit highlighting
   - Purchase driver emphasis
   - Conversion optimization
5.7. [ ] Generate subject line and body for each perspective
5.8. [ ] Create 3 variations per customer type for A/B testing
5.9. [ ] Test copy quality with sample data

**Success Criteria**: Customer-specific copy generated, trend hooks integrated naturally, multiple variations created

### 8. Specialized Strands Agents Development (Python 3.13)
**User Story**: As the system, I need specialized agents to handle specific tasks.

**Action Items**:
8.1. [ ] Create agents/trend_collector.py with Strands Agent (Python 3.13)
8.2. [ ] Configure Trend Collector with tools: get_youtube_trends, get_twitter_trends, validate_with_duckduckgo, validate_with_google_trends
7.3. [ ] Add system prompt for trend collection and validation
7.4. [ ] Create agents/brand_matcher.py with Strands Agent
7.5. [ ] Configure Brand Matcher with tools: get_brand_profile, calculate_brand_trend_alignment
7.6. [ ] Add system prompt for brand-trend matching
7.7. [ ] Create agents/copy_generator.py with Strands Agent
7.8. [ ] Configure Copy Generator with tools: generate_publisher_email_copy, generate_advertiser_email_copy, create_trend_hook
7.9. [ ] Add system prompt for copy generation
7.10. [ ] Set all agents to use Claude 3.7 Sonnet model: "us.anthropic.claude-3-7-sonnet-20250219-v1:0"
7.11. [ ] Test each agent independently

**Success Criteria**: 3 specialized agents functional, tools integrated correctly, Bedrock Claude working

### 9. Campaign Orchestrator Agent Development (Python 3.13)
**User Story**: As the system, I need a coordinator to manage the campaign generation process.

**Action Items**:
9.1. [ ] Create agents/orchestrator.py with Strands Agent (Python 3.13)
9.2. [ ] Implement `@tool call_brand_discovery(search_query, brand_type)` 
8.3. [ ] Implement `@tool call_trend_collector(region, brand_industry)` 
8.4. [ ] Implement `@tool call_brand_matcher(brand_name, brand_type, trends)`
8.5. [ ] Implement `@tool call_copy_generator(brand_matches, goal, customer_perspective)`
8.6. [ ] Add orchestration system prompt for workflow coordination
8.7. [ ] Configure orchestrator with Claude 3.7 Sonnet model
8.8. [ ] Add progress tracking and status updates
8.9. [ ] Test end-to-end campaign generation flow
8.10. [ ] Add error handling for agent failures

**Success Criteria**: Orchestrator coordinates all agents including brand discovery, workflow completes successfully, campaign generated

### 10. AgentCore Runtime Integration (Python 3.13)
**User Story**: As a developer, I need to deploy agents to AgentCore Runtime using Python 3.13.

**Action Items**:
10.1. [ ] Create runtime/agentcore_client.py (Python 3.13)
10.2. [ ] Create runtime/app.py with AgentCore entrypoints
10.3. [ ] Create runtime/handlers.py for agent request handling
10.4. [ ] Deploy all 5 agents to AgentCore Runtime
10.5. [ ] Configure agent routing and load balancing
10.6. [ ] Test agent invocation through AgentCore
10.7. [ ] Add monitoring and logging
10.8. [ ] Performance testing (<60 seconds total)

**Success Criteria**: All agents deployed to AgentCore, runtime responsive, performance acceptable

### 11. Streamlit Agent Integration (Python 3.13)
**User Story**: As a marketing manager, I need to interact with agents through Streamlit.

**Action Items**:
11.1. [ ] Import all Strands agents into streamlit_app/app.py (Python 3.13)
11.2. [ ] Create campaign_generation() function to call AgentCore orchestrator
8.3. [ ] Add progress tracking with st.progress() and st.status()
8.4. [ ] Add real-time status updates during agent execution
8.5. [ ] Handle agent errors with try/catch and user-friendly messages
8.6. [ ] Add loading spinners and progress indicators
8.7. [ ] Test complete integration with sample campaigns
8.8. [ ] Add session state management for results

**Success Criteria**: Streamlit calls agents successfully, progress shown, errors handled gracefully

### 12. Enhanced Interface with Customer Perspective (Python 3.13)
**User Story**: As a marketing manager, I need an interface that adapts to different customer types.

**Action Items**:
12.1. [ ] Add dynamic campaign goal selection based on brand type (Python 3.13):
   - Publisher goals: "App Downloads", "Platform Engagement", "Revenue Growth"
   - Advertiser goals: "Product Launch", "Brand Awareness", "Purchase Conversion"
9.2. [ ] Add region selection with API mapping:
   - US → YouTube: "US", Twitter: 23424977
   - UK → YouTube: "GB", Twitter: 23424975
   - Global → YouTube: "US", Twitter: 1
9.3. [ ] Create tabbed results display:
   - "Trends" tab with validation scores
   - "Brand Matches" tab with alignment reasoning
   - "Email Copy" tab with variations
9.4. [ ] Add export functionality (JSON, CSV formats)
9.5. [ ] Style interface with customer-specific colors and messaging
9.6. [ ] Add copy editing capabilities in results

**Success Criteria**: Interface adapts to customer type, results clearly organized, export works

### 13. Results Dashboard Enhancement (Python 3.13)
**User Story**: As a marketing manager, I want to review campaign results effectively.

**Action Items**:
13.1. [ ] Display validated trends with authenticity scores (0-1 scale) (Python 3.13)
10.2. [ ] Show brand matches with alignment reasoning and scores
10.3. [ ] Present email copy variations in comparison format
10.4. [ ] Add copy editing with st.text_area for subject and body
10.5. [ ] Include performance predictions based on trend strength
10.6. [ ] Add "Save Campaign" functionality to S3
10.7. [ ] Create campaign history view
10.8. [ ] Add copy-to-clipboard functionality

**Success Criteria**: Results clearly presented, copy editable, campaign saveable

### 14. End-to-End Testing (Python 3.13)
**User Story**: As a developer, I need to ensure the complete system works correctly.

**Action Items**:
14.1. [ ] Test complete campaign generation flow for publishers (Python 3.13)
11.2. [ ] Test complete campaign generation flow for advertisers
11.3. [ ] Validate all API connections (YouTube, Twitter, DuckDuckGo, PyTrends)
11.4. [ ] Test error handling for API failures
11.5. [ ] Test with all brand types and campaign goals
11.6. [ ] Verify copy quality and trend relevance
11.7. [ ] Performance testing (target <60 seconds total)
11.8. [ ] Test S3 integration and caching
11.9. [ ] Test export functionality

**Success Criteria**: All flows work, APIs functional, copy quality high, performance acceptable

### 15. Demo Preparation with Customer Perspectives
**User Story**: As Thrads team, I need a compelling demo showing AI value for both customer types.

**Action Items**:
15.1. [ ] Prepare publisher demo scenario:
   - Brand: Fuego.io (mobile commerce platform)
   - Goal: App Downloads
   - Target: Shopify store owners
   - Expected: Platform growth messaging with trending topics
12.2. [ ] Prepare advertiser demo scenario:
   - Brand: DJI (drone manufacturer)
   - Goal: Product Launch
   - Target: Content creators
   - Expected: Product-focused messaging with viral trends
12.3. [ ] Create before/after copy comparisons:
   - Generic copy vs AI-generated trend-aware copy
   - Show improvement metrics and engagement predictions
12.4. [ ] Document AI value proposition for each customer segment
12.5. [ ] Test demo flow multiple times for reliability
12.6. [ ] Prepare backup scenarios for API failures
12.7. [ ] Create demo script with talking points
12.8. [ ] Record demo videos for async presentation

**Success Criteria**: Both demos show clear AI value, before/after compelling, demo reliable

## 🎯 Final Success Criteria

### Technical Success:
- [ ] All 5 agents (Orchestrator, Brand Discovery, Trend Collector, Brand Matcher, Copy Generator) functional
- [ ] All 11 tools working with proper error handling (including 3 ProductHunt tools)
- [ ] Streamlit interface responsive and intuitive
- [ ] AWS S3 integration working for brand data and caching
- [ ] Real API integration working (YouTube, Twitter, DuckDuckGo, PyTrends)
- [ ] Campaign generation completes in <60 seconds
- [ ] Generated copy is relevant and engaging for both customer types

### Business Success:
- [ ] Publisher demo (Fuego.io) shows platform-focused AI improvements
- [ ] Advertiser demo (DJI) shows product-focused AI improvements
- [ ] Clear demonstration of AI value for email marketing
- [ ] Generated copy shows measurable improvement over generic templates
- [ ] System ready for prospect demonstrations
- [ ] Foundation established for production scaling

## 📊 Prototype Completion Checklist
- [ ] All 15 action item groups completed
- [ ] Python 3.13 used throughout entire stack
- [ ] End-to-end testing passed
- [ ] Demo scenarios prepared and tested
- [ ] AWS infrastructure functional
- [ ] Customer perspective handling working
- [ ] Ready for Thrads marketing team presentation