#!/usr/bin/env python3
"""
Thrads.ai Campaign Data Viewer
Show step-by-step analysis data from DynamoDB
"""

import streamlit as st
import boto3
import pandas as pd
from datetime import datetime
import json
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config import ThradsConfig

st.set_page_config(
    page_title="Campaign Data - Thrads.ai",
    page_icon="📊",
    layout="wide"
)

@st.cache_data(ttl=60)
def fetch_campaign_data(table_name, limit=50):
    """Fetch campaign data from DynamoDB table"""
    try:
        session = boto3.Session(profile_name=ThradsConfig.AWS_PROFILE)
        dynamodb = session.resource('dynamodb', region_name=ThradsConfig.AWS_REGION)
        table = dynamodb.Table(table_name)
        response = table.scan(Limit=limit)
        return response.get('Items', [])
    except Exception as e:
        st.error(f"Error accessing {table_name}: {str(e)}")
        return []

def safe_convert(value, default=0):
    """Safely convert value to number, handling DynamoDB Decimal types"""
    try:
        if isinstance(value, (list, dict)):
            return default
        # Handle DynamoDB Decimal type
        if hasattr(value, '__str__') and 'Decimal' in str(type(value)):
            return float(str(value))
        return float(value) if value is not None else default
    except:
        return default

def display_prospect_discovery():
    """Display Step 1: Prospect Discovery data"""
    st.subheader("🎯 Step 1: Prospect Discovery")
    
    prospects = fetch_campaign_data(ThradsConfig.PROSPECTS_TABLE)
    
    if prospects:
        # Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Prospects", len(prospects))
        with col2:
            publishers = len([p for p in prospects if p.get('customer_type') == 'publisher'])
            st.metric("Publishers", publishers)
        with col3:
            advertisers = len([p for p in prospects if p.get('customer_type') == 'advertiser'])
            st.metric("Advertisers", advertisers)
        
        # Data table
        df = pd.DataFrame(prospects)
        display_cols = [col for col in ['name', 'customer_type', 'category', 'votes', 'website'] if col in df.columns]
        
        if display_cols:
            st.dataframe(df[display_cols], use_container_width=True)
        
        # Show latest prospect details
        if prospects:
            with st.expander("Latest Prospect Details", expanded=False):
                latest = prospects[0]
                col_a, col_b = st.columns(2)
                with col_a:
                    st.json({k: v for k, v in latest.items() if k in ['name', 'tagline', 'description', 'votes']})
                with col_b:
                    st.json({k: v for k, v in latest.items() if k in ['customer_type', 'category', 'website', 'discovery_timestamp']})
    else:
        st.info("No prospect data found. Run a campaign to see results here.")

def display_trend_analysis():
    """Display Step 2: Trend Analysis data"""
    st.subheader("📈 Step 2: Trend Analysis")
    
    trends = fetch_campaign_data(ThradsConfig.TRENDS_TABLE)
    
    if trends:
        # Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Trends", len(trends))
        with col2:
            sources = list(set(t.get('source', 'unknown') for t in trends))
            st.metric("Sources", len(sources))
        with col3:
            avg_score = sum(safe_convert(t.get('relevance_score', 0)) for t in trends) / len(trends) if trends else 0
            st.metric("Avg Relevance", f"{avg_score:.0f}")
        
        # Display trends table
        df = pd.DataFrame(trends)
        display_cols = [col for col in ['name', 'source', 'relevance_score', 'content_analyzed', 'collected_at'] if col in df.columns]
        
        if display_cols:
            st.dataframe(df[display_cols], use_container_width=True)
        
        # Display top trends in detail
        st.markdown("#### 🔥 Top Trending Content")
        
        # Sort by relevance score
        sorted_trends = sorted(trends, key=lambda x: safe_convert(x.get('relevance_score', 0)), reverse=True)
        
        for i, trend in enumerate(sorted_trends[:5]):  # Show top 5
            with st.expander(f"🔥 {trend.get('name', 'Unknown')} (Score: {safe_convert(trend.get('relevance_score', 0))})", expanded=i<2):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**Source:** {trend.get('source', 'Unknown')}")
                    st.markdown(f"**Category:** {trend.get('category', 'Unknown')}")
                    st.markdown(f"**Relevance Score:** {safe_convert(trend.get('relevance_score', 0))}")
                with col_b:
                    st.markdown(f"**Customer Type:** {trend.get('customer_type', 'Unknown')}")
                    st.markdown(f"**Region:** {trend.get('region', 'Unknown')}")
                    if trend.get('url'):
                        st.markdown(f"**URL:** [Link]({trend['url']})")
                    st.markdown(f"**Content Analyzed:** {'✅' if trend.get('content_analyzed') else '❌'}")
                
                # Show AI-generated summary
                if trend.get('content_summary'):
                    st.markdown("**📝 AI Content Summary:**")
                    st.markdown(trend['content_summary'])
                elif trend.get('description'):
                    st.markdown(f"**Description:** {trend['description']}")
                
                # Show key insights
                if trend.get('key_insights'):
                    try:
                        insights = json.loads(trend['key_insights']) if isinstance(trend['key_insights'], str) else trend['key_insights']
                        if insights:
                            st.markdown("**🔑 Key Insights:**")
                            for insight in insights[:3]:
                                st.markdown(f"• {insight}")
                    except:
                        pass
    else:
        st.info("No trend data found. Run a campaign to see trend analysis here.")

def display_email_campaigns():
    """Display Step 3: Generated Email Campaigns"""
    st.subheader("📧 Step 3: Generated Campaigns")
    
    campaigns = fetch_campaign_data(ThradsConfig.EMAIL_CAMPAIGNS_TABLE)
    
    if campaigns:
        # Metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Campaigns", len(campaigns))
        with col2:
            unique_prospects = len(set(c.get('prospect_name', '') for c in campaigns))
            st.metric("Unique Prospects", unique_prospects)
        with col3:
            avg_trends = sum(safe_convert(c.get('trends_used', 0)) for c in campaigns) / len(campaigns) if campaigns else 0
            st.metric("Avg Trends Used", f"{avg_trends:.1f}")
        
        # Show campaigns
        for i, campaign in enumerate(campaigns[:5]):
            with st.expander(f"📧 Campaign {i+1}: {campaign.get('prospect_name', 'Unknown')}", expanded=i==0):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown(f"**Subject:** {campaign.get('subject_line', 'N/A')}")
                    st.markdown(f"**Prospect:** {campaign.get('prospect_name', 'N/A')}")
                    st.markdown(f"**Type:** {campaign.get('email_type', 'N/A')}")
                with col_b:
                    st.markdown(f"**Trends Used:** {safe_convert(campaign.get('trends_used', 0))}")
                    st.markdown(f"**Generated:** {campaign.get('generation_timestamp', 'N/A')[:19]}")
                
                if campaign.get('email_body'):
                    st.markdown("**Email Content:**")
                    st.text_area("Email Content", campaign['email_body'], height=200, disabled=True, key=f"email_{i}", label_visibility="collapsed")
    else:
        st.info("No campaign data found. Run a campaign to see generated emails here.")

def main():
    st.title("📊 Campaign Data Analysis")
    st.markdown("*Step-by-step data from AI agents stored in DynamoDB*")
    
    # Sidebar
    with st.sidebar:
        st.markdown("### 🔄 Data Controls")
        if st.button("Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
        
        st.markdown("### 📋 DynamoDB Tables")
        st.markdown(f"**Prospects:** `{ThradsConfig.PROSPECTS_TABLE}`")
        st.markdown(f"**Trends:** `{ThradsConfig.TRENDS_TABLE}`")
        st.markdown(f"**Campaigns:** `{ThradsConfig.EMAIL_CAMPAIGNS_TABLE}`")
        
        st.markdown(f"**Region:** `{ThradsConfig.AWS_REGION}`")
    
    # Display campaign data sections
    display_prospect_discovery()
    st.markdown("---")
    
    display_trend_analysis()
    st.markdown("---")
    
    display_email_campaigns()
    
    # Footer
    st.markdown("---")
    st.caption(f"Data updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    main()