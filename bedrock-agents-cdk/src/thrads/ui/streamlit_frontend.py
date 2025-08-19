#!/usr/bin/env python3
"""
Enhanced Thrads.ai Streamlit Frontend
Connects to local AgentCore with DynamoDB data retrieval for demo flow
"""

import streamlit as st
import requests
import json
import time
import boto3
from datetime import datetime
import re
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from thrads.config import FrontendConfig

# Simple data retriever without external dependencies
class ThradsDataRetriever:
    def get_session_data(self, session_id):
        return {'status': 'success', 'data': {'prospects': [], 'trends': [], 'emails': []}}
    
    def get_campaign_summary(self):
        return {'prospects_found': 0, 'trends_analyzed': 0, 'emails_generated': 0}

# Page config
st.set_page_config(
    page_title=FrontendConfig.PAGE_TITLE,
    page_icon=FrontendConfig.PAGE_ICON,
    layout=FrontendConfig.LAYOUT
)

# AgentCore configuration
AGENTCORE_URL = FrontendConfig.AGENTCORE_URL
USE_SWARM = True

# Initialize data retriever
@st.cache_resource
def get_data_retriever():
    return ThradsDataRetriever()

data_retriever = get_data_retriever()

def call_agentcore_with_session(prompt, session_id=None):
    """Call AgentCore with session tracking"""
    try:
        # Add session ID to prompt for data consistency
        if session_id:
            enhanced_prompt = f"{prompt}\n\nIMPORTANT: Use session_id '{session_id}' for all data saving operations to ensure data consistency for frontend display."
        else:
            session_id = f"session_{int(datetime.now().timestamp())}"
            enhanced_prompt = f"{prompt}\n\nIMPORTANT: Use session_id '{session_id}' for all data saving operations."
        
        # Health check
        health_check = requests.get(f"{AGENTCORE_URL}/ping", timeout=5)
        if health_check.status_code != 200:
            return "Error: AgentCore is not responding to health checks.", None
        
        # Make request
        response = requests.post(
            f"{AGENTCORE_URL}/invocations",
            headers={"Content-Type": "application/json"},
            json={"prompt": enhanced_prompt},
            timeout=300
        )
        
        if response.status_code == 200:
            return response.text, session_id
        else:
            return f"Error: HTTP {response.status_code} - {response.text}", None
            
    except requests.exceptions.ConnectionError:
        return "Error: Cannot connect to AgentCore. Make sure thrads_swarm_runtime.py is running on port 8080.", None
    except requests.exceptions.Timeout:
        return "Error: Swarm processing timed out after 5 minutes.", None
    except Exception as e:
        return f"Error: {str(e)}", None

def display_prospects_from_db(session_id):
    """Display prospects retrieved from DynamoDB"""
    session_data = data_retriever.get_session_data(session_id)
    
    if session_data['status'] == 'success' and session_data['data']['prospects']:
        prospects = session_data['data']['prospects']
        
        st.subheader(f"🎯 Discovered Prospects ({len(prospects)} found)")
        
        for i, prospect in enumerate(prospects):
            with st.expander(f"📋 Prospect {i+1}: {prospect.get('name', 'Unknown')}", expanded=True):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**Name:** {prospect.get('name', 'Unknown')}")
                    st.markdown(f"**Industry:** {prospect.get('industry', 'Unknown')}")
                    st.markdown(f"**Customer Type:** {prospect.get('customer_type', 'Unknown')}")
                with col_b:
                    st.markdown(f"**Location:** {prospect.get('location', 'Unknown')}")
                    st.markdown(f"**Votes:** {prospect.get('votes', 0)}")
                    if prospect.get('website'):
                        st.markdown(f"**Website:** {prospect['website']}")
                
                if prospect.get('description'):
                    st.markdown(f"**Description:** {prospect['description'][:200]}...")
                
                # Research button
                if st.button(f"🔍 Research {prospect.get('name', 'Company')}", key=f"research_{i}_{session_id}"):
                    with st.spinner("Searching for latest company information..."):
                        research_prompt = f"Use internet_search to find latest news, press releases, and updates about {prospect.get('name', 'Unknown')} company. Focus on recent developments, product launches, and market positioning."
                        research_response, _ = call_agentcore_with_session(research_prompt, session_id)
                        
                        st.markdown("**🔍 Latest Research Results:**")
                        st.text_area("Research Findings", research_response, height=200, disabled=True)
        
        return prospects
    else:
        st.warning("No prospects found in database for this session.")
        return []

def display_trends_from_db(session_id):
    """Display trends retrieved from DynamoDB"""
    session_data = data_retriever.get_session_data(session_id)
    
    if session_data['status'] == 'success' and session_data['data']['trends']:
        trends = session_data['data']['trends']
        
        st.subheader(f"📈 Trending Content ({len(trends)} trends)")
        
        for i, trend in enumerate(trends[:10]):  # Show top 10
            score = trend.get('combined_score', trend.get('relevance_score', 0))
            
            with st.expander(f"🔥 Trend {i+1}: {trend.get('title', trend.get('name', 'Unknown'))} (Score: {score})", expanded=i < 3):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**Source:** {trend.get('source', 'Unknown')}")
                    st.markdown(f"**Engagement:** {trend.get('view_count', trend.get('tweet_volume', 0)):,}")
                    if trend.get('relevance_score'):
                        st.markdown(f"**Relevance Score:** {trend.get('relevance_score', 0)}")
                with col_b:
                    st.markdown(f"**Rank:** #{trend.get('rank', i+1)}")
                    if trend.get('tags'):
                        st.markdown(f"**Tags:** {', '.join(trend['tags'][:3])}")
                    elif trend.get('related_keywords'):
                        st.markdown(f"**Keywords:** {', '.join(trend['related_keywords'][:3])}")
                
                if trend.get('description'):
                    st.markdown(f"**Description:** {trend['description'][:300]}...")
        
        return trends
    else:
        st.warning("No trends found in database for this session.")
        return []

def display_emails_from_db(session_id, customer_type):
    """Display email campaigns retrieved from DynamoDB"""
    session_data = data_retriever.get_session_data(session_id)
    
    if session_data['status'] == 'success' and session_data['data']['emails']:
        emails = session_data['data']['emails']
        
        st.subheader(f"📧 Generated Email Copy for {customer_type}")
        
        for email in emails:
            st.markdown(f"**Subject:** {email.get('subject_line', 'No subject found')}")
            
            if email.get('email_body'):
                st.markdown("**Email Body:**")
                st.text_area("Email Content", email['email_body'], height=250, disabled=True, key=f"email_{email.get('email_id', 'unknown')}")
            
            if email.get('call_to_action'):
                st.markdown(f"**Call to Action:** {email['call_to_action']}")
            
            # Show email metadata
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Prospect Name", email.get('prospect_name', 'Unknown'))
                st.metric("Trends Used", email.get('trends_used', 0))
            with col_b:
                st.metric("Email Type", email.get('email_type', 'thrads_pitch'))
                if email.get('generation_timestamp'):
                    st.metric("Generated", email['generation_timestamp'][:19])
            
            st.success("✅ Email generated and saved successfully!")
        
        return emails
    else:
        st.warning("No email campaigns found in database for this session.")
        return []

def main():
    # Initialize session state
    if 'current_session_id' not in st.session_state:
        st.session_state['current_session_id'] = None
    if 'campaign_generated' not in st.session_state:
        st.session_state['campaign_generated'] = False
    
    st.title("🚀 Thrads.ai - AI Email Copy Generator")
    st.markdown("*Powered by Strands Swarm Multi-Agent System with DynamoDB Storage*")
    st.info("🐝 **Enhanced Demo Mode**: Complete workflow with database storage and retrieval")
    st.markdown("**Business Model**: Publishers monetize platforms, Advertisers create compelling campaigns")
    
    # Sidebar for AgentCore status and data retrieval
    with st.sidebar:
        st.header("🔧 AgentCore Status")
        
        # Health check
        try:
            health_response = requests.get(f"{AGENTCORE_URL}/ping", timeout=5)
            if health_response.status_code == 200:
                st.success("✅ AgentCore Online")
                st.caption("Swarm runtime ready with DynamoDB integration")
            else:
                st.error(f"❌ AgentCore Offline (HTTP {health_response.status_code})")
        except:
            st.error("❌ AgentCore Offline")
        
        st.markdown("**Endpoint:** `http://127.0.0.1:8080`")
        st.markdown(f"**AWS Region:** `{FrontendConfig.AWS_REGION}`")
        st.markdown(f"**AWS Profile:** `{FrontendConfig.AWS_PROFILE}`")
        
        st.header("🐝 Swarm Agents")
        st.markdown("""
        - **trend_researcher**: ProductHunt + trends + data saving
        - **trend_scorer**: AI scoring + ranking + validation
        - **copy_writer**: Email generation + campaign saving
        - **search_specialist**: DuckDuckGo research + intelligence
        """)
        
        # Data retrieval section
        st.header("📊 Session Data Retrieval")
        
        if st.session_state.get('current_session_id'):
            st.markdown(f"**Current Session:** `{st.session_state['current_session_id']}`")
            
            if st.button("🔄 Refresh Data from DB"):
                st.rerun()
        
        # Recent data summary
        try:
            summary = data_retriever.get_campaign_summary()
            st.markdown("**Recent Activity (24h):**")
            st.metric("Prospects", summary['prospects_found'])
            st.metric("Trends", summary['trends_analyzed'])
            st.metric("Emails", summary['emails_generated'])
        except:
            st.caption("Database connection unavailable")
    
    # Main interface
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Thrads Campaign Generator")
        
        # Campaign configuration
        st.subheader("🎯 Customer Type")
        customer_type = st.selectbox(
            "Select Thrads customer type:",
            FrontendConfig.CUSTOMER_TYPES,
            help="Publishers monetize platforms with ads. Advertisers create compelling campaigns."
        )
        
        st.subheader("🏢 Industry Category")
        categories = FrontendConfig.get_categories_for_customer_type(customer_type)
        
        category = st.selectbox("Industry category:", categories)
        
        st.subheader("🌍 Geographic Region")
        region = st.selectbox("Target region:", FrontendConfig.REGIONS)
        
        st.subheader("📧 Campaign Goal")
        goals = FrontendConfig.get_goals_for_customer_type(customer_type)
        
        goal = st.selectbox("Campaign objective:", goals)
        
        st.subheader("🎯 Number of Prospects")
        num_prospects = st.selectbox("How many prospects to identify:", FrontendConfig.PROSPECT_OPTIONS, index=0)
        
        # Generate campaign
        if st.button("🚀 Generate Complete Thrads Campaign", type="primary"):
            # Create new session
            session_id = f"session_{int(datetime.now().timestamp())}"
            st.session_state['current_session_id'] = session_id
            st.session_state['campaign_generated'] = True
            
            # Enhanced prompt for complete demo workflow
            prompt = f"""Generate a complete Thrads campaign demonstration with the following requirements:

CAMPAIGN PARAMETERS:
- Customer Type: {customer_type}
- Industry: {category}
- Region: {region}
- Goal: {goal}
- Number of Prospects: {num_prospects}
- Session ID: {session_id}

REQUIRED WORKFLOW (Execute in sequence):
1. PROSPECT DISCOVERY: Use product_hunt_discover to find {num_prospects} {customer_type.lower()} prospects in {category}
2. PROSPECT RESEARCH: Use internet_search for each discovered prospect to find latest news, press releases, product launches
3. TREND COLLECTION: Use get_youtube_trends, get_twitter_trends, and google_trends_fetch to collect relevant trends
4. TREND SCORING: Use score_trend_relevance and rank_trends to identify top trends for each prospect
5. EMAIL GENERATION: Use generate_prospect_email to create personalized emails using prospect research and top trends
6. DATA SAVING: Use save_prospects_data, save_trends_data, and save_email_campaign_data with session_id '{session_id}'

CRITICAL REQUIREMENTS:
- Save ALL data to DynamoDB using session_id '{session_id}' for frontend retrieval
- Generate complete email_body (minimum 200 words) with specific trend examples
- Include prospect research findings in email personalization
- Ensure subject_line and email_body are properly populated
- Use consistent data structure for Streamlit display

DELIVERABLES:
- Discovered prospects with research insights
- Ranked trends with relevance scores
- Personalized email campaigns with complete content
- All data saved to database for retrieval"""
            
            with col2:
                st.header("📊 Campaign Execution & Results")
                
                # Progress tracking
                progress_container = st.container()
                with progress_container:
                    st.info("🔄 Starting complete campaign generation...")
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.text("🔍 Checking AgentCore connection...")
                    progress_bar.progress(10)
                    
                    status_text.text("🚀 Starting swarm collaboration...")
                    progress_bar.progress(20)
                    
                    status_text.text("🎯 Discovering prospects...")
                    progress_bar.progress(30)
                    
                    # Call AgentCore
                    response_text, session_id = call_agentcore_with_session(prompt, session_id)
                    
                    progress_bar.progress(100)
                    status_text.text("✅ Campaign generation completed!")
                    
                    # Clear progress
                    time.sleep(1)
                    progress_bar.empty()
                    status_text.empty()
                
                st.success(f"✅ Campaign completed! Session ID: `{session_id}`")
                
                # Display execution trail
                st.subheader("🔍 Execution Trail")
                with st.expander("View Agent Response", expanded=False):
                    st.text_area("Swarm Response", response_text, height=200, disabled=True)
                
                # Display data from DynamoDB
                st.subheader("📊 Campaign Results from Database")
                
                # Wait a moment for data to be saved
                time.sleep(2)
                
                # Display prospects
                prospects = display_prospects_from_db(session_id)
                
                # Display trends
                trends = display_trends_from_db(session_id)
                
                # Display emails
                emails = display_emails_from_db(session_id, customer_type)
                
                # Campaign summary
                st.subheader("📊 Campaign Summary")
                col_a, col_b, col_c = st.columns(3)
                with col_a:
                    st.metric("Prospects Found", len(prospects))
                    st.metric("Customer Type", customer_type)
                with col_b:
                    st.metric("Trends Analyzed", len(trends))
                    st.metric("Industry", category)
                with col_c:
                    st.metric("Emails Generated", len(emails))
                    st.metric("Region", region)
    
    with col2:
        if not st.session_state.get('campaign_generated', False):
            st.header("🎯 Enhanced Demo Features")
            
            st.subheader("🔄 Complete Workflow")
            st.markdown("""
            **1. Prospect Discovery & Research**
            - ProductHunt API integration for prospect discovery
            - DuckDuckGo search for latest company intelligence
            - News, press releases, and market positioning
            
            **2. Multi-Source Trend Analysis**
            - YouTube trending videos and engagement metrics
            - Twitter trending topics and tweet volumes
            - Google Trends validation and search interest
            
            **3. AI-Powered Scoring & Ranking**
            - Claude 3.7 Sonnet relevance scoring
            - Trend authenticity validation
            - Personalized ranking for each prospect
            
            **4. Personalized Email Generation**
            - Trend-aware email copy with specific examples
            - Prospect research integration for personalization
            - Complete subject lines and email bodies (200+ words)
            
            **5. Database Storage & Retrieval**
            - All data saved to DynamoDB with session tracking
            - Real-time data retrieval for frontend display
            - Consistent data structure across all components
            """)
            
            st.subheader("🛠️ Technology Stack")
            st.markdown(f"""
            **🤖 AI & Agents:**
            - Model: `{FrontendConfig.MODEL_ID}`
            - Region: `{FrontendConfig.AWS_REGION}`
            - Profile: `{FrontendConfig.AWS_PROFILE}`
            
            **☁️ AWS Services:**
            - Amazon Bedrock (Claude 3.7 Sonnet)
            - DynamoDB (Prospects, Trends, Campaigns)
            - S3 (Brand Knowledge Base)
            
            **🔗 External APIs:**
            - ProductHunt (Prospect Discovery)
            - YouTube API (Video Trends)
            - Twitter API (Social Trends)
            - Google Trends (Validation)
            - DuckDuckGo (Research)
            """)

if __name__ == "__main__":
    main()