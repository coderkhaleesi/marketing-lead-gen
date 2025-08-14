"""
Swarm Configuration for Thrads.ai
Centralized swarm parameters and safety settings
"""

from dataclasses import dataclass
from typing import Dict, Any


@dataclass
class SwarmConfig:
    """Configuration parameters for Thrads.ai swarm behavior"""
    
    # Core execution limits
    max_handoffs: int = 12
    max_iterations: int = 15
    
    # Timeout settings (in seconds)
    execution_timeout: float = 900.0  # 15 minutes total
    node_timeout: float = 180.0       # 3 minutes per agent
    
    # Safety mechanisms
    repetitive_handoff_detection_window: int = 6
    repetitive_handoff_min_unique_agents: int = 3
    
    # Performance settings
    enable_streaming: bool = True
    enable_debug_logging: bool = False
    
    @classmethod
    def get_production_config(cls) -> 'SwarmConfig':
        """Get production-optimized swarm configuration"""
        return cls(
            max_handoffs=10,
            max_iterations=12,
            execution_timeout=600.0,  # 10 minutes
            node_timeout=120.0,       # 2 minutes per agent
            repetitive_handoff_detection_window=4,
            repetitive_handoff_min_unique_agents=2,
            enable_streaming=True,
            enable_debug_logging=False
        )
    
    @classmethod
    def get_development_config(cls) -> 'SwarmConfig':
        """Get development-friendly swarm configuration"""
        return cls(
            max_handoffs=15,
            max_iterations=20,
            execution_timeout=1200.0,  # 20 minutes
            node_timeout=300.0,        # 5 minutes per agent
            repetitive_handoff_detection_window=8,
            repetitive_handoff_min_unique_agents=3,
            enable_streaming=True,
            enable_debug_logging=True
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary for Swarm constructor"""
        return {
            'max_handoffs': self.max_handoffs,
            'max_iterations': self.max_iterations,
            'execution_timeout': self.execution_timeout,
            'node_timeout': self.node_timeout,
            'repetitive_handoff_detection_window': self.repetitive_handoff_detection_window,
            'repetitive_handoff_min_unique_agents': self.repetitive_handoff_min_unique_agents
        }