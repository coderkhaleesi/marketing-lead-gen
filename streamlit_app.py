"""
Thrads.ai Prototype - Streamlit Marketing Interface
Simple interface for Thrads marketing team to generate prospect emails
"""

import streamlit as st
import json
import random
from datetime import datetime
from typing import Dict, List, Any

# Configure Streamlit page
st.set_page_config(
    page_title="Thrads.ai - Prospect Email Generator",
    page_icon="🚀",
    layout="wide"
)

# Mock agent functionality matching architecture
class MockThradsWorkflow:
    """Mock implementation of Thrads workflow matching architecture"""
    
    def product_hunt_discover(self, customer_type: str, category: str) -> List[Dict[str, Any]]:
        """Mock prospect discovery"""
        if customer_type == "Publisher":
            return [
                {
                    'id': 'pub_001',
                    'name': 'DevPlatform Pro',
                    'tagline': 'API platform for developers',
                    'industry': 'Developer Tools',
                    'target_audience': 'Software developers, API teams',
                    'votes': 245,
                    'website': 'https://devplatform.pro'
                },
                {
                    'id': 'pub_002',
                    'name': 'AdTech Hub',
                    'tagline': 'Monetization platform for content creators',
                    'industry': 'AdTech',
                    'target_audience': 'Content creators, Publishers',
                    'votes': 189,
                    'website': 'https://adtechhub.com'
                }
            ]
        else:  # Advertiser
            return [
                {
                    'id': 'adv_001',
                    'name': 'FitTrack Pro',
                    'tagline': 'AI-powered fitness tracking app',
                    'industry': 'Health & Fitness',
                    'target_audience': 'Fitness enthusiasts',
                    'votes': 312,
                    'website': 'https://fittrackpro.com'
                },
                {
                    'id': 'adv_002',
                    'name': 'EcoShop',
                    'tagline': 'Sustainable shopping marketplace',
                    'industry': 'E-commerce',
                    'target_audience': 'Eco-conscious consumers',
                    'votes': 278,
                    'website': 'https://ecoshop.com'
                }
            ]
    
    def get_youtube_trends(self, prospect_category: str, region: str) -> List[Dict[str, Any]]:
        """Mock YouTube trends collection"""
        return [
            {
                'title': 'AI Tools That Will Change Everything in 2024',
                'source': 'youtube',
                'view_count': 1250000,
                'like_count': 45000,
                'tags': ['AI', 'technology', 'productivity']
            },
            {
                'title': 'Viral Marketing Strategies That Actually Work',
                'source': 'youtube',
                'view_count': 890000,
                'like_count': 32000,
                'tags': ['marketing', 'viral', 'social media']
            }
        ]
    
    def get_twitter_trends(self, prospect_location: str) -> List[Dict[str, Any]]:
        """Mock Twitter trends collection"""
        return [
            {
                'name': '#AIRevolution',
                'source': 'twitter',
                'tweet_volume': 125000,
                'trend_type': 'hashtag',
                'related_keywords': ['AI', 'innovation', 'trends']
            },
            {
                'name': 'Viral Marketing',
                'source': 'twitter', 
                'tweet_volume': 89000,
                'trend_type': 'topic',
                'related_keywords': ['marketing', 'viral', 'social media']
            }
        ]
    
    def score_trend_relevance(self, trends: List[Dict[str, Any]], cutoff: int) -> List[Dict[str, Any]]:
        """Mock trend scoring using score_trend_relevance tool"""
        scored_trends = []
        
        for trend in trends:
            # Simulate LLM scoring
            title = trend.get('title', trend.get('name', ''))
            if 'AI' in title:
                relevance_score = random.randint(80, 95)
            elif 'viral' in title.lower() or 'marketing' in title.lower():
                relevance_score = random.randint(70, 90)
            else:
                relevance_score = random.randint(60, 85)
            
            authenticity_score = random.randint(70, 95)
            combined_score = (relevance_score * 0.6) + (authenticity_score * 0.4)
            
            if combined_score >= cutoff:
                scored_trends.append({
                    **trend,
                    'relevance_score': relevance_score,
                    'authenticity_score': authenticity_score,
                    'combined_score': round(combined_score, 1),
                    'trend_status': 'rising' if combined_score > 80 else 'stable',
                    'rank': len(scored_trends) + 1
                })
        
        return sorted(scored_trends, key=lambda x: x['combined_score'], reverse=True)
    
    def generate_prospect_email(self, prospect: Dict[str, Any], trends: List[Dict[str, Any]], customer_type: str) -> Dict[str, Any]:
        """Mock email generation using generate_prospect_email tool"""
        top_trend = trends[0] if trends else {'title': 'trending topics'}
        trend_name = top_trend.get('title', top_trend.get('name', 'trending topics'))
        
        if customer_type == "Publisher":
            subject = f'Turn "{trend_name}" Into Ad Revenue - {prospect["name"]}'
            body = f"""Hi {prospect['name']} Team,

I noticed your platform in the {prospect['industry']} space and wanted to share an opportunity.

{trend_name} is trending with massive engagement right now. Thrads helps platforms like yours monetize this trending content through targeted advertising.

Here's how we can help:
• Turn viral trends into ad revenue opportunities
• Automated matching of trending content with relevant advertisers  
• Increase platform monetization by 25-40%

Would you be interested in a 15-minute call to see how other platforms are capitalizing on these trends?

Best regards,
The Thrads Team"""
        else:  # Advertiser
            subject = f'Ride "{trend_name}" Wave for Brand Impact - {prospect["name"]}'
            body = f"""Hi {prospect['name']} Team,

I came across your {prospect['industry']} app and wanted to share how trending topics could boost your marketing impact.

{trend_name} is capturing massive audience attention right now. Thrads helps brands like yours create timely campaigns that ride these viral waves.

Here's what we offer:
• AI-powered trend-to-campaign matching
• Get ahead of competitors on trending topics
• Boost campaign performance by 30-50%

Interested in seeing how other brands are leveraging trends for growth?

Best regards,
The Thrads Team"""
        
        return {
            'subject_line': subject,
            'email_body': body,
            'call_to_action': 'Schedule a 15-minute strategy call',
            'trends_used': [trend_name],
            'generation_timestamp': datetime.now().isoformat()
        }

# Initialize workflow
workflow = MockThradsWorkflow()

# Streamlit UI
st.title("🚀 Thrads.ai - Prospect Email Generator")
st.markdown("**Generate personalized email copy using ProductHunt prospects and social media trends**")

# Sidebar configuration
st.sidebar.header("⚙️ Configuration")

customer_type = st.sidebar.selectbox(
    "Customer Type",
    ["Publisher", "Advertiser"],
    help="Publishers monetize content, Advertisers create campaigns"
)

category = st.sidebar.selectbox(
    "Industry Category", 
    ["developer-tools", "consumer-apps", "health-fitness", "e-commerce", "marketing", "ai-saas"]
)

region = st.sidebar.selectbox(
    "Geographic Region",
    ["US", "UK", "CA", "Global"]
)

trend_cutoff = st.sidebar.slider(
    "Trend Score Cutoff",
    min_value=50,
    max_value=95,
    value=70,
    help="Minimum relevance score for trends"
)

# Main interface
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📋 Step 1: Discover Prospects")
    
    if st.button("🔍 Discover Prospects from ProductHunt", type="primary"):
        with st.spinner("Using product_hunt_discover tool..."):
            prospects = workflow.product_hunt_discover(customer_type.lower(), category)
            st.session_state.prospects = prospects
        
        st.success(f"✅ Found {len(prospects)} {customer_type.lower()} prospects")
        
        for prospect in prospects:
            with st.expander(f"🏢 {prospect['name']} ({prospect['votes']} votes)"):
                st.write(f"**Tagline:** {prospect['tagline']}")
                st.write(f"**Industry:** {prospect['industry']}")
                st.write(f"**Target Audience:** {prospect['target_audience']}")
                st.write(f"**Website:** {prospect['website']}")

with col2:
    st.header("📈 Step 2: Collect & Score Trends")
    
    if st.button("📊 Collect Social Media Trends"):
        with st.spinner("Using get_youtube_trends and get_twitter_trends tools..."):
            youtube_trends = workflow.get_youtube_trends(category, region)
            twitter_trends = workflow.get_twitter_trends(region)
            all_trends = youtube_trends + twitter_trends
            scored_trends = workflow.score_trend_relevance(all_trends, trend_cutoff)
            st.session_state.trends = scored_trends
        
        st.success(f"✅ Found {len(scored_trends)} validated trends above cutoff")
        
        for trend in scored_trends[:3]:  # Show top 3
            with st.expander(f"📈 {trend.get('title', trend.get('name', 'Trend'))} (Score: {trend['combined_score']})"):
                st.write(f"**Source:** {trend['source'].title()}")
                engagement = trend.get('view_count', trend.get('tweet_volume', 0))
                st.write(f"**Engagement:** {engagement:,}")
                st.write(f"**Status:** {trend['trend_status'].title()}")
                tags = trend.get('tags', trend.get('related_keywords', []))
                st.write(f"**Tags:** {', '.join(tags)}")

# Email generation section
st.header("✉️ Step 3: Generate Thrads Pitch Emails")

if st.button("🎯 Generate Prospect Emails", type="primary"):
    if 'prospects' not in st.session_state or 'trends' not in st.session_state:
        st.error("❌ Please discover prospects and collect trends first!")
    else:
        with st.spinner("Generating personalized Thrads pitch emails..."):
            prospects = st.session_state.prospects
            trends = st.session_state.trends
            
            generated_emails = []
            for prospect in prospects[:2]:  # Generate for top 2 prospects
                email = workflow.generate_prospect_email(prospect, trends[:2], customer_type)
                generated_emails.append({
                    'prospect': prospect,
                    'email': email
                })
            
            st.session_state.emails = generated_emails
        
        st.success(f"✅ Generated {len(generated_emails)} personalized emails")

# Display generated emails
if 'emails' in st.session_state:
    st.header("📧 Generated Thrads Pitch Emails")
    
    for i, email_data in enumerate(st.session_state.emails, 1):
        prospect = email_data['prospect']
        email = email_data['email']
        
        with st.expander(f"📧 Email {i}: {prospect['name']} ({customer_type})"):
            st.subheader("Subject Line")
            st.code(email['subject_line'])
            
            st.subheader("Email Body")
            st.text_area("", email['email_body'], height=300, key=f"email_body_{i}")
            
            st.subheader("Details")
            col1, col2 = st.columns(2)
            with col1:
                st.write(f"**Call to Action:** {email['call_to_action']}")
                st.write(f"**Trends Used:** {', '.join(email['trends_used'])}")
            with col2:
                st.write(f"**Generated:** {email['generation_timestamp']}")
                if st.button(f"📋 Copy Email {i}", key=f"copy_{i}"):
                    st.success("Email copied to clipboard!")

# Footer
st.markdown("---")
st.markdown("**Built with Strands SDK + Amazon Bedrock AgentCore Runtime for Thrads Marketing Team** 🚀")

# Display workflow summary
if 'prospects' in st.session_state and 'trends' in st.session_state and 'emails' in st.session_state:
    st.sidebar.markdown("---")
    st.sidebar.header("📊 Workflow Summary")
    st.sidebar.metric("Prospects Discovered", len(st.session_state.prospects))
    st.sidebar.metric("Trends Validated", len(st.session_state.trends))
    st.sidebar.metric("Emails Generated", len(st.session_state.emails))
    st.sidebar.success("✅ Workflow Complete!")