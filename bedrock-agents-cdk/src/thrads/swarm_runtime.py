#!/usr/bin/env python3
"""
Thrads.ai Swarm Runtime
Self-organizing collaborative agent teams using Strands Swarm pattern
"""

import logging
import sys
import os
from typing import Dict, Any
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent
from strands.multiagent import Swarm
from config import ThradsConfig
from src.thrads.agents import create_swarm_agents

# Configure logging
ThradsConfig.ensure_local_dirs()  # Create log directory if it doesn't exist
logging.basicConfig(
    level=getattr(logging, ThradsConfig.LOG_LEVEL.upper()),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),  # Console output
        logging.FileHandler(ThradsConfig.LOCAL_LOG_FILE)  # File output
    ]
)
logger = logging.getLogger(__name__)

class ThradsSwarmRuntime:
    """Self-organizing collaborative agent teams for Thrads.ai"""
    
    def __init__(self, environment: str = None):
        self._environment = environment or ThradsConfig.ENVIRONMENT
        self._swarm = self._create_swarm()
        
    def _create_swarm(self) -> Swarm:
        """Create self-organizing swarm with collaborative agents"""
        # Create agents using our modular function
        self._agents = create_swarm_agents()
        
        logger.info(f"🐝 Creating self-organizing swarm with {len(self._agents)} specialist agents")
        for agent in self._agents:
            logger.info(f"  - {agent.name}")
        
        # Create Swarm with proper configuration based on reference
        return Swarm(
            self._agents,
            max_handoffs=20,
            max_iterations=20,
            execution_timeout=900.0,  # 15 minutes
            node_timeout=300.0,       # 5 minutes per agent
            repetitive_handoff_detection_window=8,  # Must have >= 3 unique agents in last 8 handoffs
            repetitive_handoff_min_unique_agents=3
        )
    
    def process_request(self, user_input: str) -> Dict[str, Any]:
        """Process request through self-organizing swarm collaboration"""
        logger.info(f"🚀 Processing request through swarm: {user_input[:100]}...")
        
        try:
            # Execute swarm - agents will self-organize and collaborate
            result = self._swarm(user_input)
            
            # Extract swarm execution metadata following reference pattern
            response_data = {
                "status": result.status,
                "swarm_type": "self_organizing_collaborative",
                "agents_used": [node.node_id for node in result.node_history],
                "total_handoffs": len(result.node_history) - 1,
                "execution_time_ms": result.execution_time,
                "total_iterations": result.execution_count,
                "token_usage": result.accumulated_usage if hasattr(result, 'accumulated_usage') else None
            }
            
            # Get the final result from swarm execution
            if hasattr(result, 'message'):
                response_data["content"] = result.message
            else:
                response_data["content"] = str(result)
            
            # Add individual agent results if available
            if hasattr(result, 'results'):
                response_data["agent_results"] = {}
                for agent_name, agent_result in result.results.items():
                    if hasattr(agent_result, 'result'):
                        response_data["agent_results"][agent_name] = str(agent_result.result)
            
            logger.info(f"✅ Swarm collaboration completed: {result.status}")
            logger.info(f"   Agents used: {response_data['agents_used']}")
            logger.info(f"   Total handoffs: {response_data['total_handoffs']}")
            logger.info(f"   Execution time: {response_data['execution_time_ms']}ms")
            
            return response_data
            
        except Exception as e:
            logger.error(f"❌ Swarm execution failed: {e}")
            return {
                "status": "FAILED",
                "error": str(e),
                "content": f"Swarm collaboration failed: {e}",
                "swarm_type": "self_organizing_collaborative"
            }

# Initialize AgentCore App
app = BedrockAgentCoreApp()
runtime = ThradsSwarmRuntime()

@app.entrypoint
async def invoke(payload):
    """AgentCore entrypoint for swarm processing"""
    logger.info("📥 Received Thrads.ai swarm request")
    
    try:
        if isinstance(payload, dict):
            user_input = payload.get("prompt", "Hello")
        else:
            user_input = str(payload)
        
        result = runtime.process_request(user_input)
        yield {"swarm_result": result}
        
    except Exception as e:
        logger.error(f"❌ Swarm runtime error: {e}")
        yield {"error": str(e)}

if __name__ == "__main__":
    logger.info("🚀 Starting Thrads.ai Self-Organizing Swarm Runtime...")
    logger.info(f"🔧 Environment: {runtime._environment}")
    logger.info(f"🤖 Model: {ThradsConfig.BEDROCK_MODEL_ID}")
    logger.info(f"🔧 Profile: {ThradsConfig.AWS_PROFILE}")
    logger.info(f"🌍 Region: {ThradsConfig.AWS_REGION}")
    logger.info(f"🐝 Swarm Agents: {len(runtime._swarm.agents)} specialists")
    logger.info("   Features:")
    logger.info("   - Self-organizing collaborative teams")
    logger.info("   - Dynamic coordination through shared memory")
    logger.info("   - Autonomous handoffs between specialists")
    logger.info("   - Collective intelligence with safety mechanisms")
    
    app.run(host=ThradsConfig.AGENTCORE_HOST, port=ThradsConfig.AGENTCORE_PORT)