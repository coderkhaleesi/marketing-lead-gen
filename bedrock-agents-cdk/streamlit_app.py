#!/usr/bin/env python3
"""
Thrads.ai - Main Streamlit Application
AI-powered email copy generation with multi-agent collaboration
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
import sys
from pathlib import Path

project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from config import ThradsConfig

st.set_page_config(
    page_title="Thrads.ai - AI Email Copy Generator",
    page_icon="🎯",
    layout="wide"
)

# Simple professional styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
</style>
""", unsafe_allow_html=True)

AGENTCORE_URL = f"http://{ThradsConfig.AGENTCORE_HOST}:{ThradsConfig.AGENTCORE_PORT}"

@st.cache_data(ttl=60)
def load_categories():
    try:
        with open('thrads_categories.json', 'r') as f:
            return json.load(f)
    except:
        return {
            "publisher_categories": {
                "AI & ML Platforms": ["AI Tools & APIs", "Machine Learning Platforms"],
                "SaaS Platforms": ["Project Management", "CRM & Sales Tools"],
                "Developer Platforms": ["Code Editors & IDEs", "API Management"]
            },
            "advertiser_categories": {
                "Tech Brands": ["Cloud Services", "Software Companies"],
                "Consumer Brands": ["E-commerce Retailers", "Fashion & Lifestyle"]
            },
            "collections": ["Featured Today", "Trending This Week", "Recently Launched"],
            "publisher_goals": ["Increase Ad Revenue", "Improve Ad Fill Rates"],
            "advertiser_goals": ["Reach Target Audience", "Increase Brand Awareness"]
        }

def check_swarm_runtime_status():
    """Check if Swarm Runtime is available"""
    try:
        response = requests.get(f"{AGENTCORE_URL}/ping", timeout=5)
        return response.status_code == 200
    except requests.exceptions.ConnectionError:
        return False
    except requests.exceptions.Timeout:
        return False
    except Exception:
        return False

def invoke_swarm_with_progress(prompt, session_id, status_placeholder, progress_placeholder, response_placeholder):
    """Invoke Strands Swarm with real-time progress tracking"""
    try:
        if not session_id:
            session_id = f"session_{int(datetime.now().timestamp())}"
        
        enhanced_prompt = f"""{prompt}

IMPORTANT: Use session_id '{session_id}' for data tracking."""
        
        # Call AgentCore runtime with keep-alive
        status_placeholder.info("🔄 Initializing Strands Swarm...")
        progress_placeholder.progress(10)
        
        # Use session with keep-alive for long connections
        session = requests.Session()
        session.headers.update({
            "Content-Type": "application/json",
            "Connection": "keep-alive"
        })
        
        response = session.post(
            f"{AGENTCORE_URL}/invocations",
            json={"prompt": enhanced_prompt},
            timeout=900  # 15 minutes for multi-agent processing
        )
        
        if response.status_code == 200:
            status_placeholder.info("🤖 Multi-agent collaboration in progress...")
            progress_placeholder.progress(50)
            
            # Parse response
            response_text = response.text
            
            # Try to extract swarm metadata
            try:
                import json
                response_data = json.loads(response_text)
                
                if "swarm_result" in response_data:
                    swarm_result = response_data["swarm_result"]
                    
                    # Show agent collaboration details
                    if swarm_result.get("agents_used"):
                        agents_list = ", ".join(swarm_result["agents_used"])
                        status_placeholder.success(f"🤝 Agents collaborated: {agents_list}")
                    
                    if swarm_result.get("total_handoffs"):
                        progress_placeholder.progress(95)
                        status_placeholder.info(f"🔄 {swarm_result['total_handoffs']} agent handoffs completed")
                    
                    progress_placeholder.progress(100)
                    status_placeholder.success("✅ Swarm collaboration completed!")
                    
                    return response_text, session_id, True
                    
            except json.JSONDecodeError:
                # Handle non-JSON response
                pass
            
            # Fallback for non-structured response
            progress_placeholder.progress(100)
            status_placeholder.success("✅ AI processing completed!")
            
            return response_text, session_id, True
        else:
            return f"Error: HTTP {response.status_code}", None, False
            
    except requests.exceptions.ConnectionError as e:
        status_placeholder.error(f"🚫 Connection Error: Cannot reach Swarm Runtime at {AGENTCORE_URL}")
        return f"Connection Error: {str(e)}", None, False
    except requests.exceptions.Timeout as e:
        status_placeholder.error("⏰ Timeout: Swarm processing took too long")
        return f"Timeout Error: {str(e)}", None, False
    except Exception as e:
        status_placeholder.error(f"❌ Unexpected Error: {str(e)}")
        return f"Error: {str(e)}", None, False

def invoke_swarm_basic(prompt, session_id=None):
    """Basic Swarm invocation without progress tracking"""
    try:
        if not session_id:
            session_id = f"session_{int(datetime.now().timestamp())}"
        
        enhanced_prompt = f"""{prompt}

IMPORTANT: Use session_id '{session_id}' for data tracking."""
        
        response = requests.post(
            f"{AGENTCORE_URL}/invocations",
            headers={"Content-Type": "application/json"},
            json={"prompt": enhanced_prompt},
            timeout=900  # 15 minutes for multi-agent processing
        )
        
        if response.status_code == 200:
            return response.text, session_id, True
        else:
            return f"Error: HTTP {response.status_code}", None, False
            
    except requests.exceptions.ConnectionError:
        return "Error: AI System unavailable", None, False
    except Exception as e:
        return f"Error: {str(e)}", None, False

def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>🎯 Thrads.ai</h1>
        <h3>AI-Powered Email Copy Generator</h3>
        <p>Connect Publishers with Advertisers through AI-generated campaigns</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load categories
    categories = load_categories()
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔧 System Status")
        if check_swarm_runtime_status():
            st.success("✅ Swarm Runtime Online")
        else:
            st.error("❌ Swarm Runtime Offline")
        
        st.markdown("### 🤖 AI Capabilities")
        st.markdown("""
        - **Prospect Discovery** (ProductHunt)
        - **Trend Analysis** (YouTube, Twitter)
        - **Content Generation** (AI Email Copy)
        - **Multi-Agent Collaboration**
        """)
    
    # Main demo interface
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("## 🚀 Generate Campaign")
        
        # Core inputs
        customer_type = st.selectbox("Customer Type:", ["Publishers", "Advertisers"])
        
        if customer_type == "Publishers":
            main_cat = st.selectbox("Platform Type:", list(categories['publisher_categories'].keys()))
            category = st.selectbox("Category:", categories['publisher_categories'][main_cat])
            goal = st.selectbox("Goal:", categories['publisher_goals'])
        else:
            main_cat = st.selectbox("Brand Type:", list(categories['advertiser_categories'].keys()))
            category = st.selectbox("Category:", categories['advertiser_categories'][main_cat])
            goal = st.selectbox("Goal:", categories['advertiser_goals'])
        
        collection = st.selectbox("Collection:", categories['collections'])
        region = st.selectbox("Region:", ["US", "UK", "EU", "Global"])
        prospects = st.selectbox("Prospects:", [1, 2, 3], index=1)
        
        # Generate button
        if st.button("🚀 Generate AI Campaign", type="primary", use_container_width=True):
            session_id = f"demo_{int(datetime.now().timestamp())}"
            
            # Core demo prompt
            prompt = f"""THRADS DEMO: Generate campaign for {customer_type} in {category}.

DEMO PARAMETERS:
- Type: {customer_type}
- Category: {category}
- Collection: {collection}
- Goal: {goal}
- Region: {region}
- Prospects: {prospects}

DEMO WORKFLOW:
1. Find {prospects} {customer_type.lower()} prospects from ProductHunt using category "{category}" and collection "{collection}"
2. Collect trending content from YouTube and Twitter related to {category}
3. Generate personalized email campaigns targeting {category} companies
4. Save all data with proper session tracking

IMPORTANT: Use the specific category "{category}" and collection filter "{collection}" when discovering prospects to ensure relevance.

Focus on demonstrating core AI capabilities and business value."""
            
            with col2:
                st.markdown("## 📊 AI Demo Results")
                
                # Real-time AI processing with streaming
                with st.container():
                    st.info("🔄 AI Agents Processing...")
                    
                    # Create placeholders for real-time updates
                    status_placeholder = st.empty()
                    progress_placeholder = st.empty()
                    response_placeholder = st.empty()
                    
                    # Initialize response tracking
                    if 'ai_output' not in st.session_state:
                        st.session_state.ai_output = []
                    
                    st.session_state.ai_output = []  # Reset for new request
                    
                    # Invoke Swarm with progress tracking and retry
                    max_retries = 2
                    for attempt in range(max_retries):
                        try:
                            if attempt > 0:
                                status_placeholder.warning(f"🔄 Retrying connection (attempt {attempt + 1})...")
                                time.sleep(2)
                            
                            response, session_id, success = invoke_swarm_with_progress(
                                prompt, session_id, status_placeholder, progress_placeholder, response_placeholder
                            )
                            break  # Success, exit retry loop
                            
                        except requests.exceptions.ConnectionError:
                            if attempt < max_retries - 1:
                                status_placeholder.warning("🔄 Connection dropped, retrying...")
                                continue
                            else:
                                # Final fallback
                                status_placeholder.info("🔄 Using fallback connection...")
                                response, session_id, success = invoke_swarm_basic(prompt, session_id)
                                break
                        except Exception as e:
                            if attempt < max_retries - 1:
                                status_placeholder.warning(f"🔄 Error occurred, retrying: {str(e)[:50]}...")
                                continue
                            else:
                                response, session_id, success = f"Error: {str(e)}", None, False
                                break
                    
                    # Clear placeholders when done
                    if success:
                        status_placeholder.empty()
                        progress_placeholder.empty()
                
                if success:
                    st.success(f"✅ Campaign Generated! Session: {session_id}")
                    
                    # Show results
                    st.markdown("### 🎯 Demo Results")
                    
                    try:
                        # Parse AI response for better display
                        if "swarm_result" in response or "agents_used" in response:
                            try:
                                data = json.loads(response)
                                result = data.get("swarm_result", data)
                                
                                # Show agent collaboration
                                if result.get("agents_used"):
                                    st.markdown("**🤖 AI Agents Collaborated:**")
                                    for agent in result["agents_used"]:
                                        st.markdown(f"- {agent.replace('_', ' ').title()}")
                                
                                # Show data persistence results
                                if "prospects_saved" in str(response):
                                    st.success("✅ Prospects discovered and saved to database")
                                if "trends_saved" in str(response):
                                    st.success("✅ Trends analyzed and saved with AI summaries")
                                if "email_saved" in str(response):
                                    st.success("✅ Email campaigns generated and saved")
                                
                                # Show campaign content
                                if result.get("content"):
                                    st.markdown("**📋 Generated Campaign:**")
                                    st.text_area("Campaign Content", result["content"], height=300, label_visibility="collapsed")
                                    
                            except json.JSONDecodeError:
                                # Handle non-JSON response
                                st.markdown("**📋 AI Campaign Results:**")
                                
                                # Check for success indicators in text
                                if "prospects_saved" in response:
                                    st.success("✅ Prospects discovered and saved")
                                if "trends_saved" in response:
                                    st.success("✅ Trends analyzed with AI content summaries")
                                if "email_saved" in response:
                                    st.success("✅ Email campaigns generated")
                                
                                st.text_area("Campaign Results", response, height=400, label_visibility="collapsed")
                        else:
                            st.markdown("**📋 AI Campaign Output:**")
                            
                            # Show data persistence indicators
                            if "saved" in response.lower():
                                st.info("💾 Campaign data saved to database for analysis")
                            
                            st.text_area("Campaign Results", response, height=400, label_visibility="collapsed")
                            
                    except Exception as e:
                        st.markdown("**📋 AI Response:**")
                        st.text_area("AI Response", response, height=400, label_visibility="collapsed")
                    
                    # Demo summary with data indicators
                    st.markdown("### 📊 Demo Summary")
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric("Customer Type", customer_type)
                        if "prospects_saved" in response:
                            st.caption("✅ Prospects saved")
                    with col_b:
                        st.metric("Category", category)
                        if "trends_saved" in response:
                            st.caption("✅ Trends analyzed")
                    with col_c:
                        st.metric("Prospects", prospects)
                        if "email_saved" in response:
                            st.caption("✅ Emails generated")
                    
                    # Link to data analysis
                    if "saved" in response.lower():
                        st.info(f"📊 **View Results**: Session `{session_id}` data is now available in the Campaign Data page")
                
                else:
                    st.error(f"❌ Demo Failed: {response}")
    
    with col2:
        if 'session_id' not in locals():
            st.markdown("## 🎯 Core Capabilities")
            
            st.markdown("### 🤖 AI-Powered Discovery")
            st.markdown("""
            - **ProductHunt Integration**: Find qualified prospects
            - **Company Research**: Gather business intelligence
            - **Market Analysis**: Understand target segments
            """)
            
            st.markdown("### 📈 Real-Time Trends")
            st.markdown("""
            - **YouTube Trends**: Video content analysis
            - **Twitter Trends**: Social media insights
            - **Trend Validation**: AI-powered relevance scoring
            """)
            
            st.markdown("### ✍️ Personalized Content")
            st.markdown("""
            - **AI Email Generation**: Custom copy for each prospect
            - **Trend Integration**: Include relevant trending topics
            - **Business Context**: Tailored messaging per industry
            """)
            
            st.markdown("### 🎯 Business Value")
            st.markdown("""
            **For Publishers:**
            - Increase ad revenue through better targeting
            - Attract premium advertisers
            
            **For Advertisers:**
            - Reach qualified audiences on publisher platforms
            - Improve campaign performance and ROI
            """)
    
    # Simple footer
    st.markdown("---")
    st.info("💡 **View Campaign Data**: Check the 'Campaign Data' page to see individual prospects, AI-analyzed trends with content summaries, and generated email campaigns from your sessions")
    st.markdown("**Thrads.ai** - Connecting Publishers and Advertisers through AI")

if __name__ == "__main__":
    main()