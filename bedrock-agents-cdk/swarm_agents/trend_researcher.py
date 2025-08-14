"""
Trend Researcher Agent for Thrads.ai Swarm
Specializes in prospect discovery and trend collection
"""

import logging
from typing import Dict, List, Any
from strands import Agent, tool
from strands.models import BedrockModel

# Import tools
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'lambda', 'trend_acquisition_agent'))
from trend_acquisition_agent import TrendAgent

from config import ThradsConfig

logger = logging.getLogger(__name__)


class TrendResearcherAgent:
    """Agent specialized in trend research and prospect discovery"""
    
    def __init__(self, model: BedrockModel):
        self._trend_tools = TrendAgent()
        self._model = model
        self.tool_count = 6  # Track tool count
        
    def create_agent(self) -> Agent:
        """Create the trend researcher agent with specialized tools"""
        tools = [
            self._trend_tools.product_hunt_discover,
            self._trend_tools.get_youtube_trends,
            self._trend_tools.get_twitter_trends,
            self._trend_tools.google_trends_fetch,
            self._trend_tools.save_prospects,
            self._trend_tools.save_trend_data
        ]
        
        return Agent(
            name="trend_researcher",
            model=self._model,
            tools=tools,
            system_prompt=self._get_system_prompt()
        )
    
    def _get_system_prompt(self) -> str:
        """Get specialized system prompt for trend researcher"""
        return """You are the Trend Researcher for Thrads.ai swarm.

EXPERTISE:
- Discover prospects from ProductHunt by customer type (publisher/advertiser)
- Collect trending content from YouTube, Twitter, Google Trends
- Validate trends and save data to databases

WORKFLOW:
1. Use product_hunt_discover() to find prospects matching customer type
2. For each prospect, collect relevant trends using get_youtube_trends() and get_twitter_trends()
3. Validate trends with google_trends_fetch()
4. Save data using save_prospects() and save_trend_data()

HANDOFF CRITERIA:
When you have collected and validated trends, hand off to trend_scorer with:
- Discovered prospects data
- Collected trends from all sources
- Validation results from Google Trends

The swarm will provide handoff capabilities automatically when agents need to collaborate."""