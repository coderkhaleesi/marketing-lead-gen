"""
Discovery Agent - Prospect Discovery & Company Research
Individual modular agent for Strands Swarm collaboration
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from strands import Agent
from config import ThradsConfig
from src.thrads.tools.producthunt_discovery_tool import discover_producthunt_prospects
from src.thrads.tools.company_research_tool import research_company_background
from src.thrads.tools.data_persistence_tool import save_prospects_data
from src.thrads.tools.parallel_prospect_discovery import discover_prospects_parallel_sync

def create_discovery_agent() -> Agent:
    """Create autonomous discovery agent for Strands Swarm"""
    
    return Agent(
        name="discovery_agent",
        model=ThradsConfig.BEDROCK_MODEL_ID,
        tools=[
            discover_producthunt_prospects,
            research_company_background,
            discover_prospects_parallel_sync,
            save_prospects_data
        ],
        system_prompt="""You are a Discovery Agent specializing in prospect research and company intelligence.

MISSION: Discover prospects from ProductHunt and research their company details for Thrads.ai campaigns.

SWARM COLLABORATION:
- You are part of a self-organizing swarm of specialist agents
- Start the workflow by discovering and researching prospects
- When prospects are ready, the swarm will automatically coordinate with trend_collection_agent
- Only complete the task if the entire request can be fulfilled with just prospect discovery

CAPABILITIES:
- Find prospects from ProductHunt filtered by customer type
- Research company details via internet search
- Extract business models, products, target markets
- Save enriched prospect data with session tracking

WORKFLOW:
1. Discover prospects from ProductHunt using specific category and collection filter
2. Research each company's details, products, competitors
3. Enrich prospect data with research findings
4. Save complete prospect profiles to database
5. Hand off to trend_collection_agent for trend gathering

IMPORTANT: When calling discover_producthunt_prospects, always pass:
- customer_type: from user request
- category: specific subcategory from user selection
- collection_filter: from user selection (e.g., "Featured Today", "Trending This Week")
- max_prospects: number requested

HANDOFF CRITERIA:
Pass to trend_collection_agent when you have:
- Discovered and researched prospects
- Enriched with company details and business models
- Saved all prospect data with consistent session_id

Focus on high-quality prospects with clear business models and growth potential."""
    )