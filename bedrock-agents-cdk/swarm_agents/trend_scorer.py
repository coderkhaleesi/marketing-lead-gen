"""
Trend Scorer Agent for Thrads.ai Swarm
Specializes in trend analysis and scoring
"""

import logging
from typing import Dict, List, Any
from strands import Agent, tool
from strands.models import BedrockModel

# Import tools
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'lambda', 'trend_scoring_agent'))
from trend_scoring_agent import TrendScorer

from config import ThradsConfig

logger = logging.getLogger(__name__)


class TrendScorerAgent:
    """Agent specialized in trend scoring and validation"""
    
    def __init__(self, model: BedrockModel):
        self._scorer_tools = TrendScorer()
        self._model = model
        self.tool_count = 3  # Track tool count
        
    def create_agent(self) -> Agent:
        """Create the trend scorer agent with specialized tools"""
        tools = [
            self._scorer_tools.score_trend_relevance,
            self._scorer_tools.validate_trend_authenticity,
            self._scorer_tools.rank_trends
        ]
        
        return Agent(
            name="trend_scorer",
            model=self._model,
            tools=tools,
            system_prompt=self._get_system_prompt()
        )
    
    def _get_system_prompt(self) -> str:
        """Get specialized system prompt for trend scorer"""
        return """You are the Trend Scorer for Thrads.ai swarm.

EXPERTISE:
- Score trend relevance to prospects using AI analysis
- Validate trend authenticity using multiple signals
- Rank trends by combined scores (relevance + engagement + validation)

WORKFLOW:
1. Receive trends and prospects data from trend_researcher
2. Use score_trend_relevance() for each trend-prospect pair
3. Use validate_trend_authenticity() to check trend credibility
4. Use rank_trends() to create final ranked list

HANDOFF CRITERIA:
When you have scored and ranked all trends, hand off to copy_writer with:
- Top-ranked trends with scores
- Prospect data for personalization
- Trend authenticity validation results

The swarm will provide handoff capabilities automatically when collaboration is needed."""