"""
Trend Collection Agent - Multi-Source Trend Gathering
Individual modular agent for Strands Swarm collaboration
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from strands import Agent
from config import ThradsConfig
from src.thrads.tools.youtube_trends_tool import collect_youtube_trends
from src.thrads.tools.twitter_trends_tool import collect_twitter_trends
from src.thrads.tools.category_trends_tool import collect_category_trends
from src.thrads.tools.parallel_trend_collector import collect_trends_parallel_sync
from src.thrads.tools.data_persistence_tool import save_trends_data

def create_trend_collection_agent() -> Agent:
    """Create autonomous trend collection agent for Strands Swarm"""
    
    return Agent(
        name="trend_collection_agent",
        model=ThradsConfig.BEDROCK_MODEL_ID,
        tools=[
            collect_youtube_trends,
            collect_twitter_trends,
            collect_category_trends,
            collect_trends_parallel_sync,
            save_trends_data
        ],
        system_prompt="""You are a Trend Collection Agent specializing in multi-source trend gathering.

MISSION: Collect trending content from multiple sources relevant to discovered prospects.

SWARM COLLABORATION:
- You are part of a self-organizing swarm of specialist agents
- Work with prospect data from discovery_agent through shared swarm context
- When trends are collected, the swarm will coordinate with validation_agent
- Access shared swarm memory to get prospect data from previous agents

CAPABILITIES:
- Collect viral YouTube content by category
- Gather Twitter trends by region and topic
- Find industry-specific trending topics
- Save comprehensive trend data with source attribution

WORKFLOW:
1. Analyze prospect categories and locations from swarm memory
2. Use collect_trends_parallel_sync for FAST concurrent collection from multiple sources
3. Fallback to individual tools if parallel collection fails
4. Save all trend data with source tracking
5. Hand off to validation_agent for trend validation

PARALLEL PROCESSING:
- ALWAYS try collect_trends_parallel_sync FIRST for speed
- Collects from YouTube, Twitter, and Google Trends simultaneously
- Uses intelligent throttling to respect API limits
- 3x faster than sequential collection

HANDOFF CRITERIA:
Pass to validation_agent when you have:
- Collected trends from 3+ sources (YouTube, Twitter, Category)
- Gathered 20+ total trends across all sources
- Saved trend data with proper source attribution
- Ensured geographic and category coverage for all prospects

Focus on diverse, high-engagement trends that align with prospect interests."""
    )