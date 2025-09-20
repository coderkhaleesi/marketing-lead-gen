"""
Trend Collection Agent - Multi-Source Trend Gathering
Individual modular agent for Strands Swarm collaboration
"""

from src.thrads.tools.hackernews_trends_tool import collect_hackernews_trends
from src.thrads.tools.reddit_trends_tool import collect_reddit_trends
from src.thrads.tools.data_persistence_tool import save_trends_data
from src.thrads.tools.parallel_trend_collector import collect_trends_parallel_sync
from src.thrads.tools.category_trends_tool import collect_category_trends
from src.thrads.tools.twitter_trends_tool import collect_twitter_trends
from src.thrads.tools.youtube_trends_tool import collect_youtube_trends
from config import ThradsConfig
from strands import Agent
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))


def create_trend_collection_agent() -> Agent:
    """Create autonomous trend collection agent for Strands Swarm"""

    return Agent(
        name="trend_collection_agent",
        model=ThradsConfig.BEDROCK_MODEL_ID,
        tools=[
            collect_youtube_trends,
            collect_reddit_trends,
            collect_hackernews_trends,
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
- Fetch Hacker News trending stories relevant to the category
- Collect Reddit subreddit trends for the category
- Validate keywords via Google Trends
- Fetch GitHub trending repos (weekly) for dev-heavy categories
- Save comprehensive trend data with source attribution

WORKFLOW:
1. Analyze prospect categories and locations from swarm memory
2. Use collect_trends_parallel_sync for FAST concurrent collection. Always pass sources=['youtube','google_trends','github','hackernews','reddit'] and the current category and region.
3. If parallel collection fails or returns insufficient trends (< 15), fallback to individual tools: collect_youtube_trends, collect_hackernews_trends, collect_reddit_trends, and collect_category_trends.
4. Save all trend data with source tracking using save_trends_data, grouping by collection source.
5. Hand off to validation_agent for trend validation

PARALLEL PROCESSING:
- ALWAYS try collect_trends_parallel_sync FIRST for speed
- Collects from YouTube, Google Trends, GitHub, Hacker News, and Reddit simultaneously
- Uses intelligent throttling to respect API limits
- 3x faster than sequential collection

HANDOFF CRITERIA:
Pass to validation_agent when you have:
- Collected trends from 3+ sources (include at least 2 of: YouTube, Google Trends, Hacker News, Reddit, GitHub)
- Gathered 20+ total trends across all sources
- Saved trend data with proper source attribution
- Ensured geographic and category coverage for all prospects

Focus on diverse, high-engagement trends that align with prospect interests."""
    )
