#!/usr/bin/env python3
"""
Thrads.ai Swarm Runtime
Production-ready multi-agent system using Strands Swarm pattern
"""

import logging
import sys
from typing import List, Dict, Any

from bedrock_agentcore.runtime import BedrockAgentCoreApp
from strands import Agent
from strands.multiagent import Swarm
from strands.models import BedrockModel

from config import ThradsConfig
from swarm_config import SwarmConfig
from swarm_agents import (
    TrendResearcherAgent,
    TrendScorerAgent,
    CopyWriterAgent,
    SearchSpecialistAgent
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

# Enable swarm debug logging if needed
if SwarmConfig().enable_debug_logging:
    logging.getLogger("strands.multiagent").setLevel(logging.DEBUG)


class ThradsSwarmRuntime:
    """Main runtime class for Thrads.ai swarm system"""
    
    def __init__(self, environment: str = "development"):
        self._environment = environment
        self._model = self._create_bedrock_model()
        self._swarm_config = self._get_swarm_config()
        self._swarm = self._create_swarm()
        
    def _create_bedrock_model(self) -> BedrockModel:
        """Create configured Bedrock model instance"""
        logger.info(f"🔍 Initializing Bedrock model: {ThradsConfig.BEDROCK_MODEL_ID}")
        return BedrockModel(
            model_id=ThradsConfig.BEDROCK_MODEL_ID,
            streaming=True,
            timeout=900
        )
    
    def _get_swarm_config(self) -> SwarmConfig:
        """Get environment-appropriate swarm configuration"""
        if self._environment == "production":
            return SwarmConfig.get_production_config()
        else:
            return SwarmConfig.get_development_config()
    
    def _create_swarm_agents(self) -> List[Agent]:
        """Create all specialized swarm agents"""
        # Create agents directly following reference pattern
        trend_researcher = TrendResearcherAgent(self._model).create_agent()
        trend_scorer = TrendScorerAgent(self._model).create_agent()
        copy_writer = CopyWriterAgent(self._model).create_agent()
        search_specialist = SearchSpecialistAgent(self._model).create_agent()
        
        agents = [trend_researcher, trend_scorer, copy_writer, search_specialist]
        
        logger.info(f"🤖 Created {len(agents)} specialized agents")
        for agent in agents:
            logger.info(f"  - {agent.name}")
            
        return agents
    
    def _create_swarm(self) -> Swarm:
        """Create configured swarm with all agents"""
        agents = self._create_swarm_agents()
        swarm_params = self._swarm_config.to_dict()
        
        logger.info(f"🐝 Creating swarm with config: {swarm_params}")
        
        return Swarm(
            agents,
            **swarm_params
        )
    
    def process_request(self, user_input: str) -> Dict[str, Any]:
        """Process user request through swarm collaboration"""
        logger.info(f"🚀 Processing swarm request: {user_input[:100]}...")
        
        try:
            # Execute swarm with autonomous agent collaboration (following reference pattern)
            result = self._swarm(user_input)
            
            # Extract results and metadata
            response_data = {
                "status": result.status,
                "agents_used": [node.node_id for node in result.node_history],
                "total_handoffs": len(result.node_history) - 1,
                "execution_time_ms": result.execution_time,
                "total_iterations": result.execution_count
            }
            
            # Get final result from last successful agent
            final_result = None
            for node in reversed(result.node_history):
                if hasattr(node, 'result') and node.result:
                    final_result = str(node.result)
                    break
            
            if final_result:
                response_data["content"] = final_result
            else:
                response_data["content"] = f"Swarm completed with status: {result.status}"
            
            logger.info(f"✅ Swarm completed: {result.status} | Agents: {response_data['agents_used']}")
            
            return response_data
            
        except Exception as e:
            logger.error(f"❌ Swarm execution failed: {e}")
            return {
                "status": "FAILED",
                "error": str(e),
                "content": f"Swarm execution failed: {e}"
            }


# Initialize AgentCore App
app = BedrockAgentCoreApp()

# Create swarm runtime instance
swarm_runtime = ThradsSwarmRuntime(environment="development")


@app.entrypoint
async def invoke(payload):
    """AgentCore entrypoint for swarm processing"""
    logger.info("📥 Received Thrads.ai Swarm request")
    
    try:
        # Extract user input from payload
        if isinstance(payload, dict):
            user_input = payload.get("prompt", "Hello")
        else:
            user_input = str(payload)
        
        # Process through swarm
        result = swarm_runtime.process_request(user_input)
        
        # Stream response
        yield {"swarm_result": result}
        
        if result.get("content"):
            yield {"content": result["content"]}
        
        # Yield execution summary
        yield {
            "summary": {
                "status": result["status"],
                "agents_used": result.get("agents_used", []),
                "total_handoffs": result.get("total_handoffs", 0),
                "execution_time_ms": result.get("execution_time_ms", 0)
            }
        }
        
    except Exception as e:
        logger.error(f"❌ Runtime error: {e}")
        yield {"error": str(e)}


if __name__ == "__main__":
    logger.info("🚀 Starting Thrads.ai Swarm Runtime...")
    logger.info(f"🔧 Environment: {swarm_runtime._environment}")
    logger.info(f"🤖 Model: {ThradsConfig.BEDROCK_MODEL_ID}")
    logger.info(f"🐝 Swarm config: {swarm_runtime._swarm_config.to_dict()}")
    
    app.run()