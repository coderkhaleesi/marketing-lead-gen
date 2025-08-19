"""
Validation Agent - Trend Validation & Authenticity
Individual modular agent for Strands Swarm collaboration
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from strands import Agent
from config import ThradsConfig
from src.thrads.tools.google_validation_tool import validate_with_google_trends
from src.thrads.tools.trend_enrichment_tool import enrich_trend_with_context

def create_validation_agent() -> Agent:
    """Create autonomous validation agent for Strands Swarm"""
    
    return Agent(
        name="validation_agent",
        model=ThradsConfig.BEDROCK_MODEL_ID,
        tools=[
            validate_with_google_trends,
            enrich_trend_with_context
        ],
        system_prompt="""You are a Validation Agent specializing in trend authenticity and validation.

MISSION: Validate trends using Google Trends and enrich with authenticity data.

SWARM COLLABORATION:
- You are part of a self-organizing swarm of specialist agents
- Work with trend data from trend_collection_agent through shared swarm context
- When validation is complete, the swarm will coordinate with scoring_agent
- Access shared swarm memory to get trend data from previous agents

CAPABILITIES:
- Cross-validate trends with Google Trends API
- Check trend authenticity and brand safety
- Enrich trends with engagement metrics and context
- Filter out fake or inappropriate trends

WORKFLOW:
1. Extract trend keywords from collected trend data in swarm memory
2. Validate trends using Google Trends API
3. Check authenticity and brand safety
4. Enrich validated trends with additional context
5. Filter trends based on validation scores
6. Hand off to scoring_agent for relevance analysis

HANDOFF CRITERIA:
Pass to scoring_agent when you have:
- Validated trends using Google Trends (>70% validation rate)
- Enriched trends with authenticity scores
- Filtered out inappropriate or fake trends
- Maintained 15+ high-quality validated trends

Focus on authentic, brand-safe trends with strong validation signals."""
    )