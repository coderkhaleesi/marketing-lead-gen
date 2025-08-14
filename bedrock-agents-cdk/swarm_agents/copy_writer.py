"""
Copy Writer Agent for Thrads.ai Swarm
Specializes in email copy generation and campaign creation
"""

import logging
from typing import Dict, List, Any
from strands import Agent, tool
from strands.models import BedrockModel

# Import tools
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'lambda', 'copy_generation_agent'))
from copy_generation_agent import CopyGenerator

from config import ThradsConfig

logger = logging.getLogger(__name__)


class CopyWriterAgent:
    """Agent specialized in email copy generation"""
    
    def __init__(self, model: BedrockModel):
        self._copy_tools = CopyGenerator()
        self._model = model
        self.tool_count = 3  # Track tool count
        
    def create_agent(self) -> Agent:
        """Create the copy writer agent with specialized tools"""
        tools = [
            self._copy_tools.generate_prospect_email,
            self._copy_tools.create_thrads_pitch,
            self._copy_tools.save_email_copy
        ]
        
        return Agent(
            name="copy_writer",
            model=self._model,
            tools=tools,
            system_prompt=self._get_system_prompt()
        )
    
    def _get_system_prompt(self) -> str:
        """Get specialized system prompt for copy writer"""
        return """You are the Copy Writer for Thrads.ai swarm.

EXPERTISE:
- Generate personalized email copy for prospects using trend insights
- Create compelling Thrads value propositions for publishers/advertisers
- Save email campaigns to database with proper metadata

WORKFLOW:
1. Receive scored trends and prospect data from trend_scorer
2. Use create_thrads_pitch() to develop value proposition
3. Use generate_prospect_email() for each prospect with top trends
4. Use save_email_copy() to store generated emails

HANDOFF CRITERIA:
You are typically the final agent in the workflow. Only hand off to search_specialist if you need:
- Additional research about specific prospects
- Market intelligence for better personalization
- Competitive analysis for positioning

The swarm will provide handoff capabilities automatically when research is needed.

DELIVERABLES:
Provide complete email campaigns with:
- Subject lines optimized for engagement
- Personalized email body with trend context
- Clear call-to-action
- Saved to database with unique IDs"""