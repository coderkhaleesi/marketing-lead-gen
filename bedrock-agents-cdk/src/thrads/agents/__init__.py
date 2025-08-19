"""
Thrads.ai Agents - Individual modular agents for Strands Swarm
"""

from .discovery_agent import create_discovery_agent
from .trend_collection_agent import create_trend_collection_agent
from .validation_agent import create_validation_agent
from .scoring_agent import create_scoring_agent
from .content_agent import create_content_agent
from .parallel_research_agent import create_parallel_research_agent

def create_swarm_agents():
    """Create all individual agents for Strands Swarm collaboration"""
    return [
        create_discovery_agent(),
        create_trend_collection_agent(),
        create_validation_agent(),
        create_scoring_agent(),
        create_content_agent(),
        create_parallel_research_agent()
    ]

__all__ = [
    "create_discovery_agent",
    "create_trend_collection_agent",
    "create_validation_agent", 
    "create_scoring_agent",
    "create_content_agent",
    "create_swarm_agents"
]