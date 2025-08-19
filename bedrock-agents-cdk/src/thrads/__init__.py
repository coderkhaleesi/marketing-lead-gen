"""
Thrads.ai - Optimized Strands Swarm Implementation
"""

__version__ = "1.0.0"

from config import ThradsConfig
from .agents import create_swarm_agents
from .swarm_runtime import ThradsSwarmRuntime

__all__ = [
    "ThradsConfig",
    "create_swarm_agents",
    "ThradsSwarmRuntime"
]