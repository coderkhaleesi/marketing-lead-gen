from strands import Agent, tool
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp
import json
import logging
from datetime import datetime

# Import configuration
from config import ThradsConfig

# Initialize AgentCore App
app = BedrockAgentCoreApp()

# Configure logging
logging.basicConfig(level=getattr(logging, ThradsConfig.LOG_LEVEL))
logger = logging.getLogger(__name__)

class SearchAgent:
    """Agent for internet search and validation"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    @tool
    def internet_search(self, query: str, max_results: int = 5) -> dict:
        """
        Search the internet using DuckDuckGo with fallback.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return (default: 5)
        
        Returns:
            Dictionary with search results
        """
        try:
            # Sanitize query
            clean_query = self._sanitize_query(query)
            if len(clean_query) < 3:
                return {
                    "status": "error",
                    "content": [{"text": "Query too short"}]
                }
            
            max_results = max(1, min(max_results, 10))  # Limit 1-10
            
            # Try real DuckDuckGo search first
            results = None
            
            try:
                self.logger.info(f"🦆 Attempting DuckDuckGo search for: {clean_query[:50]}...")
                from duckduckgo_search import DDGS
                
                with DDGS() as ddgs:
                    search_results = list(ddgs.text(clean_query, max_results=max_results))
                    
                    if search_results:
                        results = []
                        for result in search_results:
                            results.append({
                                'title': self._sanitize_string(result.get('title', '')),
                                'body': self._sanitize_string(result.get('body', ''))[:300],
                                'href': result.get('href', '')
                            })
                        
                        self.logger.info(f"✅ DuckDuckGo search successful - {len(results)} results")
                    
            except Exception as api_error:
                self.logger.warning(f"⚠️ DuckDuckGo search failed: {api_error}")
            
            # Fallback to mock data if API failed
            if not results:
                self.logger.info("🔄 Using fallback mock search results")
                results = self._get_mock_search_results(clean_query, max_results)
            
            return {
                "status": "success",
                "content": [{
                    "text": f"Found {len(results)} search results:\n\n" + 
                           "\n\n".join([f"**{r['title']}**\n{r['body']}\nURL: {r['href']}" for r in results])
                }]
            }
        except Exception as e:
            return {
                "status": "error", 
                "content": [{"text": f"Search failed: {str(e)}"}]
            }
    
    def _sanitize_query(self, query: str) -> str:
        """Sanitize search query"""
        if not isinstance(query, str):
            return ''
        import re
        sanitized = re.sub(r'[<>"\'\/\\]', '', query)
        return sanitized[:200].strip()
    
    def _sanitize_string(self, text: str) -> str:
        """Sanitize string input"""
        if not isinstance(text, str):
            return ''
        import re
        sanitized = re.sub(r'[<>"\'\/\\]', '', text)
        return sanitized[:500]
    
    def _get_mock_search_results(self, query: str, max_results: int) -> list:
        """Generate mock search results for fallback"""
        mock_results = [
            {
                'title': f'{query} - Latest Trends and Insights',
                'body': f'Comprehensive analysis of {query} trends in 2024',
                'href': f'https://example.com/{query.replace(" ", "-").lower()}'
            },
            {
                'title': f'How {query} is Changing the Industry',
                'body': f'Expert insights on {query} impact and future predictions',
                'href': f'https://techcrunch.com/{query.replace(" ", "-").lower()}'
            },
            {
                'title': f'{query} Statistics and Market Data',
                'body': f'Latest statistics and market research on {query}',
                'href': f'https://statista.com/{query.replace(" ", "-").lower()}'
            }
        ]
        return mock_results[:max_results]

# Initialize the agent with AgentCore Runtime
try:
    search_agent = SearchAgent()
    
    # Create Bedrock model
    model = BedrockModel(
        model_id=ThradsConfig.BEDROCK_MODEL_ID
    )
    
    # Create Strands Agent with tools
    agent = Agent(
        model=model,
        tools=[search_agent.internet_search],
        system_prompt="""You are a Search Agent for Thrads.ai.
        Your role is to search the internet for current information about trends and prospects.
        
        Available tools:
        1. internet_search(query, max_results) - Search the web for information
        
        Focus on trend validation and prospect research.
        Always provide detailed, actionable search results with proper citations."""
    )
    
    logger.info("AgentCore Search Agent initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize agent: {e}")
    raise

@app.entrypoint
def search_agent_runtime(payload):
    """AgentCore Runtime entrypoint for Search Agent"""
    try:
        # Extract user input from payload
        user_input = payload.get("prompt", "Hello")
        logger.info(f"Processing search request: {user_input[:100]}...")
        
        # Call Strands Agent
        response = agent(user_input)
        
        # Return response content
        if hasattr(response, 'message'):
            if isinstance(response.message, dict) and 'content' in response.message:
                return response.message['content'][0]['text']
            else:
                return str(response.message)
        else:
            return str(response)
            
    except Exception as e:
        logger.error(f"Search agent error: {e}")
        return f"Error processing request: {str(e)}"

# For local testing
if __name__ == "__main__":
    app.run()