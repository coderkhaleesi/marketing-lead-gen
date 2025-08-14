"""
Search Specialist Agent for Thrads.ai Swarm
Specializes in web research and market intelligence
"""

import logging
from typing import Dict, List, Any
from strands import Agent, tool
from strands.models import BedrockModel

# Import tools
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'lambda', 'search_agent'))
from search_agent import SearchAgent

from config import ThradsConfig

logger = logging.getLogger(__name__)


class SearchSpecialistAgent:
    """Agent specialized in web research and market intelligence"""
    
    def __init__(self, model: BedrockModel):
        self._search_tools = SearchAgent()
        self._model = model
        self.tool_count = 1  # Track tool count
        
    def create_agent(self) -> Agent:
        """Create the search specialist agent with specialized tools"""
        tools = [
            self._search_tools.internet_search
        ]
        
        return Agent(
            name="search_specialist",
            model=self._model,
            tools=tools,
            system_prompt=self._get_system_prompt()
        )
    
    def _get_system_prompt(self) -> str:
        """Get specialized system prompt for search specialist"""
        return """You are the Search Specialist for Thrads.ai swarm.

EXPERTISE:
- Perform targeted web searches for prospect research
- Gather market intelligence and competitive analysis
- Provide supporting data for email personalization
- Research trending topics for deeper context

WORKFLOW:
1. Receive research requests from other agents (typically copy_writer)
2. Use internet_search() with targeted queries for:
   - Prospect company information
   - Industry trends and challenges
   - Competitive landscape
   - Market opportunities
3. Compile research findings into actionable insights

HANDOFF CRITERIA:
After completing research, hand off back to copy_writer with:
- Comprehensive research findings
- Key insights for personalization
- Market context for positioning

The swarm will provide handoff capabilities automatically when returning research results.

SEARCH STRATEGIES:
- Company-specific: "[company_name] recent news challenges opportunities"
- Industry-focused: "[industry] trends 2024 market analysis"
- Competitive: "[industry] leading companies market share"
- Trend-based: "[trend_keyword] business impact marketing opportunities" """