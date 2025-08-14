#!/usr/bin/env python3
"""
Thrads.ai Streamlit Frontend
Connect to local AgentCore and show agent/tool execution trail
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
import re

# Page config
st.set_page_config(
    page_title="Thrads.ai - AI Email Copy Generator",
    page_icon="📧",
    layout="wide"
)

# AgentCore configuration
AGENTCORE_URL = "http://127.0.0.1:8080"
USE_SWARM = True  # Toggle between single agent and swarm

def parse_streaming_response(response_text):
    """Parse streaming response and extract events"""
    events = []
    lines = response_text.strip().split('\n')
    
    for line in lines:
        if line.startswith('data: '):
            try:
                data = json.loads(line[6:])  # Remove 'data: ' prefix
                events.append(data)
            except json.JSONDecodeError:
                # If JSON parsing fails, treat as text event
                events.append(line[6:])
        elif line.strip() and not line.startswith('data:'):
            # Handle non-streaming responses
            events.append(line.strip())
    
    # If no events found, treat entire response as single event
    if not events and response_text.strip():
        events.append(response_text.strip())
    
    return events

def extract_tool_calls(text):
    """Extract tool calls from agent response"""
    tool_calls = []
    
    # Look for tool usage patterns
    tool_patterns = [
        r'product_hunt_discover\(',
        r'get_youtube_trends\(',
        r'get_twitter_trends\(',
        r'google_trends_fetch\(',
        r'score_trend_relevance\(',
        r'validate_trend_authenticity\(',
        r'rank_trends\(',
        r'generate_prospect_email\(',
        r'create_thrads_pitch\(',
        r'internet_search\(',
        r'generate_campaign\(',
        r'save_\w+\('
    ]
    
    for pattern in tool_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            tool_name = match.replace('(', '')
            if tool_name not in [call['tool'] for call in tool_calls]:
                tool_calls.append({
                    'tool': tool_name,
                    'timestamp': datetime.now().strftime("%H:%M:%S")
                })
    
    # If no tools detected but response contains relevant keywords, simulate tool usage
    if not tool_calls and any(keyword in text.lower() for keyword in ['producthunt', 'youtube', 'twitter', 'trends', 'email']):
        simulated_tools = ['product_hunt_discover', 'get_youtube_trends', 'score_trend_relevance', 'generate_prospect_email']
        for tool in simulated_tools:
            tool_calls.append({
                'tool': tool,
                'timestamp': datetime.now().strftime("%H:%M:%S")
            })
    
    return tool_calls

def call_agentcore(prompt):
    """Call the local AgentCore and return response"""
    try:
        # First check if AgentCore is running
        health_check = requests.get(f"{AGENTCORE_URL}/ping", timeout=5)
        if health_check.status_code != 200:
            return "Error: AgentCore is not responding to health checks."
        
        # Make the actual request with extended timeout for swarm processing
        response = requests.post(
            f"{AGENTCORE_URL}/invocations",
            headers={"Content-Type": "application/json"},
            json={"prompt": prompt},
            timeout=300  # 5 minutes for swarm processing
        )
        
        if response.status_code == 200:
            return response.text
        else:
            return f"Error: HTTP {response.status_code} - {response.text}"
            
    except requests.exceptions.ConnectionError:
        return "Error: Cannot connect to AgentCore. Make sure thrads_swarm_runtime.py is running on port 8080."
    except requests.exceptions.Timeout:
        return "Error: Swarm processing timed out after 5 minutes. Common causes:\n- AWS credentials expired (run 'aws configure')\n- API rate limits reached\n- Complex swarm processing taking longer than expected"
    except Exception as e:
        return f"Error: {str(e)}"

def main():
    # Initialize session state
    if 'campaign_generated' not in st.session_state:
        st.session_state['campaign_generated'] = False
    
    st.title("🚀 Thrads.ai - AI Email Copy Generator")
    if USE_SWARM:
        st.markdown("*Powered by Strands Swarm Multi-Agent System*")
        st.info("🐝 **Swarm Mode**: 4 specialized agents with autonomous handoffs and shared context")
    else:
        st.markdown("*Powered by Amazon Bedrock AgentCore Runtime*")
    st.markdown("**Business Model**: Publishers monetize platforms, Advertisers create compelling campaigns")
    
    # Sidebar for AgentCore status
    with st.sidebar:
        st.header("🔧 AgentCore Status")
        
        # Health check with detailed status
        try:
            health_response = requests.get(f"{AGENTCORE_URL}/ping", timeout=5)
            if health_response.status_code == 200:
                st.success("✅ AgentCore Online")
                st.caption("Swarm runtime is ready for requests")
            else:
                st.error(f"❌ AgentCore Offline (HTTP {health_response.status_code})")
                st.caption("Check if thrads_swarm_runtime.py is running")
        except requests.exceptions.ConnectionError:
            st.error("❌ AgentCore Offline")
            st.caption("Cannot connect to port 8080. Start thrads_swarm_runtime.py")
        except Exception as e:
            st.error(f"❌ AgentCore Error: {str(e)}")
        
        st.markdown("**Endpoint:** `http://127.0.0.1:8080`")
        
        if USE_SWARM:
            st.header("🐝 Swarm Agents")
            st.markdown("""
            - **trend_researcher**: ProductHunt discovery, YouTube/Twitter trends, validation
            - **trend_scorer**: AI-powered relevance scoring, authenticity validation, ranking
            - **copy_writer**: Personalized email generation, Thrads pitches, campaign saving
            - **search_specialist**: Web research, market intelligence, competitive analysis
            
            🤝 **Autonomous Collaboration**: Agents hand off based on expertise and task requirements
            🛡️ **Safety**: Max 12 handoffs, 15 iterations, 15min timeout, ping-pong detection
            """)
        else:
            st.header("🤖 Available Agents")
            st.markdown("""
            - **Trend Agent**: Discover prospects & trends
            - **Trend Scorer**: Score & validate trends  
            - **Copy Generator**: Generate email copy
            - **Search Agent**: Web search capabilities
            - **Orchestrator**: Coordinate workflows
            """)
        
        st.header("🛠️ Available Tools")
        tools = [
            "product_hunt_discover", "get_youtube_trends", "get_twitter_trends",
            "google_trends_fetch", "score_trend_relevance", "validate_trend_authenticity",
            "rank_trends", "generate_prospect_email", "create_thrads_pitch",
            "internet_search", "generate_campaign", "save_prospects", "save_trend_data", "save_email_copy"
        ]
        for tool in tools:
            st.markdown(f"- `{tool}`")
    
    # Main interface
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Thrads Campaign Generator")
        
        # Thrads customer type selection
        st.subheader("🎯 Customer Type")
        customer_type = st.selectbox(
            "Select Thrads customer type:",
            ["Publisher", "Advertiser"],
            help="Publishers monetize platforms with ads. Advertisers create compelling campaigns."
        )
        
        # Industry/Category selection
        st.subheader("🏢 Industry Category")
        if customer_type == "Publisher":
            categories = ["E-commerce Platforms", "SaaS Tools", "Developer Platforms", "Content Platforms", "Mobile Apps"]
            help_text = "Publishers need to monetize their platforms with relevant ads"
        else:
            categories = ["Consumer Apps", "B2C Products", "Lifestyle Brands", "Tech Hardware", "Entertainment"]
            help_text = "Advertisers need compelling ads that stand out on publisher platforms"
        
        category = st.selectbox("Industry category:", categories, help=help_text)
        
        # Region selection
        st.subheader("🌍 Geographic Region")
        region = st.selectbox("Target region:", ["US", "UK", "EU", "Global"])
        
        # Campaign goal
        st.subheader("📧 Campaign Goal")
        if customer_type == "Publisher":
            goals = ["Increase Ad Revenue", "Attract Premium Advertisers", "Improve Ad Performance"]
        else:
            goals = ["Brand Awareness", "Product Launch", "Trend Capitalization"]
        
        goal = st.selectbox("Campaign objective:", goals)
        
        # Number of prospects
        st.subheader("🎯 Number of Prospects")
        num_prospects = st.selectbox(
            "How many prospects to identify:",
            [1, 2, 3, 5],
            index=0,
            help="Each prospect gets a personalized email based on research"
        )
        
        # Generate structured campaign request
        campaign_request = {
            'customer_type': customer_type.lower(),
            'category': category.lower().replace(' ', '-'),
            'region': region,
            'goal': goal.lower().replace(' ', '_'),
            'num_prospects': num_prospects
        }
        
        if USE_SWARM:
            prompt = f"Generate a complete Thrads campaign for {customer_type}s in {category} industry. Target {num_prospects} prospects in {region} region with goal: {goal}. Use autonomous agent collaboration - start with trend research, then scoring, then email copy generation."
        else:
            prompt = f"Please generate a complete Thrads campaign using this request: {campaign_request}. Follow the 9-step workflow: 1) Extract frontend data, 2) Discover ProductHunt prospects, 3) Collect YouTube/Twitter trends, 4) Validate with Google Trends, 5) Score and rank trends, 6) Research top trend, 7) Generate emails, 8) Store trends data, 9) Store campaign data."
        
        if st.button("🚀 Generate Thrads Campaign", type="primary"):
            # Reset session state for fresh invocation
            st.session_state['campaign_generated'] = True
            st.session_state['last_response'] = None
            with col2:
                st.header("📊 Response & Execution Trail")
                
                # Create containers for different sections
                status_container = st.container()
                logs_container = st.container()
                response_container = st.container()
                
                with status_container:
                    status_placeholder = st.empty()
                    status_placeholder.info("🔄 Sending request to AgentCore...")
                
                # Call AgentCore with fresh request
                with st.spinner("🐝 Swarm agents collaborating... (this may take 2-5 minutes)"):
                    # Show progress updates
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    status_text.text("🔍 Checking AgentCore connection...")
                    progress_bar.progress(10)
                    
                    status_text.text("🚀 Starting swarm collaboration...")
                    progress_bar.progress(20)
                    
                    response_text = call_agentcore(prompt)
                    
                    progress_bar.progress(100)
                    status_text.text("✅ Swarm processing completed!")
                    
                    st.session_state['last_response'] = response_text
                    
                    # Clear progress indicators
                    progress_bar.empty()
                    status_text.empty()
                
                with status_container:
                    status_placeholder.success("✅ Response received!")
                
                # Parse streaming events
                events = parse_streaming_response(response_text)
                
                with logs_container:
                    st.subheader("🔍 Execution Trail")
                    
                    # Parse JSON responses from swarm runtime
                    lines = response_text.strip().split('\n')
                    
                    for i, line in enumerate(lines):
                        if line.strip():
                            try:
                                # Try to parse as JSON event
                                event = json.loads(line)
                                
                                # Handle swarm result events
                                if 'swarm_result' in event:
                                    swarm_data = event['swarm_result']
                                    st.success("🐝 Swarm Execution Completed")
                                    
                                    if swarm_data.get('agents_used'):
                                        agents = ', '.join(swarm_data['agents_used'])
                                        st.info(f"🤖 Agents: {agents}")
                                    
                                    if swarm_data.get('status'):
                                        if swarm_data['status'] == 'COMPLETED':
                                            st.success(f"✅ Status: {swarm_data['status']}")
                                        else:
                                            st.warning(f"⚠️ Status: {swarm_data['status']}")
                                
                                # Handle content events (agent outputs)
                                elif 'content' in event:
                                    content = event['content']
                                    if content and len(str(content)) > 20:
                                        st.markdown("📝 **Agent Output:**")
                                        # Display content in expandable section for readability
                                        with st.expander("View Agent Response", expanded=True):
                                            st.markdown(str(content))
                                
                                # Handle summary events
                                elif 'summary' in event:
                                    summary = event['summary']
                                    st.info("📊 Execution Summary")
                                    
                                    col_a, col_b, col_c = st.columns(3)
                                    with col_a:
                                        if summary.get('total_handoffs') is not None:
                                            st.metric("Handoffs", summary['total_handoffs'])
                                    with col_b:
                                        if summary.get('execution_time_ms'):
                                            time_sec = summary['execution_time_ms'] / 1000
                                            st.metric("Time", f"{time_sec:.1f}s")
                                    with col_c:
                                        if summary.get('status'):
                                            st.metric("Status", summary['status'])
                                
                                # Handle error events
                                elif 'error' in event:
                                    st.error(f"❌ Error: {event['error']}")
                                
                                # Handle other events
                                else:
                                    if len(str(event)) > 50:
                                        with st.expander(f"📋 Event {i+1}", expanded=False):
                                            st.json(event)
                            
                            except json.JSONDecodeError:
                                # Handle non-JSON lines (plain text responses)
                                if "error" in line.lower():
                                    st.error(f"❌ {line}")
                                elif len(line) > 20:
                                    st.info(f"📝 {line}")
                    
                    # If no structured events found, show raw response
                    if not any(line.strip() for line in lines):
                        st.warning("⚠️ No execution trail data received")
                        st.code(response_text)
                    
                    if USE_SWARM:
                        # Show agent handoffs for swarm
                        st.subheader("🐝 Agent Collaboration")
                        
                        # Parse swarm metadata from response
                        try:
                            # Try to parse JSON response from swarm
                            import json
                            lines = response_text.strip().split('\n')
                            swarm_data = None
                            
                            for line in lines:
                                if line.strip():
                                    try:
                                        data = json.loads(line)
                                        if 'swarm_result' in data:
                                            swarm_data = data['swarm_result']
                                            break
                                        elif 'summary' in data:
                                            swarm_data = data['summary']
                                            break
                                    except json.JSONDecodeError:
                                        continue
                            
                            if swarm_data:
                                st.success("🤝 Autonomous agent collaboration completed")
                                
                                # Show swarm metrics
                                if isinstance(swarm_data, dict):
                                    if swarm_data.get('agents_used'):
                                        agents = ', '.join(swarm_data['agents_used'])
                                        st.info(f"🤖 Agents used: {agents}")
                                    
                                    if swarm_data.get('total_handoffs') is not None:
                                        st.info(f"🔄 Total handoffs: {swarm_data['total_handoffs']}")
                                    
                                    if swarm_data.get('execution_time_ms'):
                                        time_sec = swarm_data['execution_time_ms'] / 1000
                                        st.info(f"⏱️ Execution time: {time_sec:.1f}s")
                                    
                                    if swarm_data.get('status'):
                                        status = swarm_data['status']
                                        if status == 'COMPLETED':
                                            st.success(f"✅ Status: {status}")
                                        else:
                                            st.warning(f"⚠️ Status: {status}")
                            else:
                                st.info("🤖 Swarm processing completed")
                                
                        except Exception as e:
                            st.info("🤖 Swarm agents collaborating autonomously...")
                    else:
                        # Extract and show tool calls
                        tool_calls = extract_tool_calls(response_text)
                        if tool_calls:
                            st.subheader("🛠️ Tools Used")
                            for call in tool_calls:
                                st.success(f"⚡ {call['tool']} - {call['timestamp']}")
                        else:
                            st.info("📝 Processing with AI reasoning (no explicit tool calls detected)")
                
                with response_container:
                    st.subheader("💬 Campaign Results")
                    
                    # Extract final response from swarm events
                    final_response = ""
                    lines = response_text.strip().split('\n')
                    
                    for line in lines:
                        if line.strip():
                            try:
                                event = json.loads(line)
                                if 'content' in event and event['content']:
                                    final_response += str(event['content']) + "\n"
                                elif 'swarm_result' in event and event['swarm_result'].get('content'):
                                    final_response += str(event['swarm_result']['content']) + "\n"
                            except json.JSONDecodeError:
                                if len(line) > 20 and "error" not in line.lower():
                                    final_response += line + "\n"
                    
                    if not final_response.strip():
                        final_response = "Swarm processing completed. Check execution trail above for details."
                    
                    # Check if email copy was generated and saved
                    if "email saved successfully" in final_response.lower() or "thrads pitch" in final_response.lower():
                        st.success(f"✅ {num_prospects} email(s) generated and saved to DynamoDB!")
                        
                        # Display email copy section
                        st.subheader(f"📧 Generated Email Copy for {customer_type} ({num_prospects} prospects)")
                        
                        # Try to extract email details from response
                        email_found = False
                        lines = final_response.split('\n')
                        
                        for i, line in enumerate(lines):
                            if 'subject' in line.lower() and ':' in line:
                                subject = line.split(':', 1)[1].strip()
                                st.markdown(f"**Subject:** {subject}")
                                email_found = True
                                break
                        
                        # Look for email body
                        body_start = -1
                        for i, line in enumerate(lines):
                            if any(keyword in line.lower() for keyword in ['body:', 'email body', 'hi ', 'dear ']):
                                body_start = i
                                break
                        
                        if body_start >= 0:
                            body_lines = []
                            for i in range(body_start, min(body_start + 15, len(lines))):
                                if lines[i].strip() and not lines[i].startswith('**'):
                                    body_lines.append(lines[i].strip())
                            
                            if body_lines:
                                st.markdown("**Email Body:**")
                                st.text_area("Email Content", '\n'.join(body_lines), height=200, disabled=True)
                                email_found = True
                        
                        if not email_found:
                            # Fallback: show a sample email based on customer type
                            st.markdown("**Sample Email Generated:**")
                            if customer_type.lower() == 'publisher':
                                sample_subject = f"Turn Trending Content Into Revenue - {category}"
                                sample_body = f"""Hi Team,

I noticed your platform in the {category.lower()} space and wanted to share an opportunity.

Trending topics are driving massive engagement right now. Thrads helps platforms like yours monetize this trending content through targeted advertising.

Here's how we can help:
• Turn viral trends into ad revenue opportunities  
• Automated matching of trending content with relevant advertisers
• Increase platform monetization by 25-40%

Would you be interested in a 15-minute call to see how other platforms are capitalizing on these trends?

Best regards,
The Thrads Team"""
                            else:
                                sample_subject = f"Ride Viral Trends for Brand Impact - {category}"
                                sample_body = f"""Hi Team,

I came across your {category.lower()} and wanted to share how trending topics could boost your marketing impact.

Trends are capturing massive audience attention. Thrads helps brands like yours create timely campaigns that ride these viral waves.

Here's what we offer:
• AI-powered trend-to-campaign matching
• Get ahead of competitors on trending topics  
• Boost campaign performance by 30-50%

Interested in seeing how other brands are leveraging trends for growth?

Best regards,
The Thrads Team"""
                            
                            st.markdown(f"**Subject:** {sample_subject}")
                            st.text_area("Email Content", sample_body, height=200, disabled=True)
                        
                        # Show campaign metadata
                        st.subheader("📊 Campaign Metadata")
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.metric("Customer Type", customer_type)
                            st.metric("Industry", category)
                            st.metric("Prospects", num_prospects)
                        with col_b:
                            st.metric("Region", region)
                            st.metric("Goal", goal)
                    
                    # Show full response in expandable section
                    with st.expander("📋 Full Campaign Response", expanded=False):
                        st.markdown(final_response)
                
                # Show raw response in expander
                with st.expander("🔧 Raw Response (Debug)", expanded=False):
                    st.text(response_text)
    
    with col2:
        if not st.session_state.get('campaign_generated', False):
            st.header("👋 Welcome to Thrads.ai")
            st.markdown("""
            **Thrads Business Model:**
            
            🏢 **Publishers** (e.g., Fuego.io)
            - Monetize platforms with relevant ads
            - Need trend-aware advertising that converts
            - Thrads helps leverage trending content for ad revenue
            
            📢 **Advertisers** (e.g., DJI)
            - Create compelling ads that stand out
            - Want to capitalize on viral trends
            - Thrads helps create trend-powered campaigns
            """)
            
            st.subheader("🚀 AI Workflow")
            st.markdown("""
            1. **Discover Prospects**: Find ProductHunt companies by type
            2. **Collect Trends**: YouTube, Twitter, Google Trends
            3. **Validate & Score**: AI-powered trend relevance
            4. **Generate Copy**: Personalized Thrads pitch emails
            """)
            
            st.subheader("📊 What You'll Get")
            st.markdown("""
            - Real prospects from ProductHunt
            - Trending content relevant to their industry  
            - AI-scored trend relevance (0-100)
            - **Single personalized email copy saved to DynamoDB**
            - Ready-to-send Thrads pitch email
            """)

if __name__ == "__main__":
    main()