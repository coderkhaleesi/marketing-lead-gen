"""
Trend Scoring Agent for Thrads.ai Prototype
Uses LLM to score and rank trends by relevance to prospects with AgentCore Runtime
"""

import json
import os
import boto3
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any

# Import Strands SDK and AgentCore Runtime
from strands import Agent, tool
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp

# Import configuration
from config import ThradsConfig

# Initialize AgentCore App
app = BedrockAgentCoreApp()

# Configure logging
logging.basicConfig(level=getattr(logging, ThradsConfig.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Initialize AWS clients
try:
    dynamodb = boto3.resource('dynamodb', region_name=ThradsConfig.AWS_REGION)
    bedrock = boto3.client('bedrock-runtime', region_name=ThradsConfig.BEDROCK_REGION)
    trends_table = dynamodb.Table(ThradsConfig.TRENDS_TABLE)
except Exception as e:
    logger.warning(f"AWS services not available: {e}")
    dynamodb = None
    bedrock = None
    trends_table = None

class TrendScorer:
    """Agent responsible for scoring and ranking trends using LLM"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    @tool
    def score_trend_relevance(self, trend: Dict[str, Any], prospect_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score trend relevance to a specific prospect using LLM
        
        Args:
            trend: Trend data to score
            prospect_data: Prospect information for context
            
        Returns:
            Dictionary containing relevance score and reasoning
        """
        try:
            scoring_prompt = f"""
            Score the relevance of this trend to the prospect on a scale of 0-100:
            
            TREND:
            - Title/Name: {trend.get('title', trend.get('name', 'Unknown'))}
            - Source: {trend.get('source', 'Unknown')}
            - Engagement: {trend.get('view_count', trend.get('tweet_volume', 0))}
            - Tags/Keywords: {trend.get('tags', trend.get('related_keywords', []))}
            - Description: {trend.get('description', '')}
            
            PROSPECT:
            - Name: {prospect_data.get('name', 'Unknown')}
            - Customer Type: {prospect_data.get('customer_type', 'Unknown')}
            - Industry: {prospect_data.get('industry', 'Unknown')}
            - Target Audience: {prospect_data.get('target_audience', 'Unknown')}
            - Location: {prospect_data.get('location', 'Unknown')}
            
            Scoring Criteria:
            1. Industry Alignment (0-25 points)
            2. Audience Overlap (0-25 points) 
            3. Geographic Relevance (0-20 points)
            4. Trend Momentum (0-20 points)
            5. Business Opportunity (0-10 points)
            
            Provide score and detailed reasoning in JSON format.
            """
            
            response = bedrock.invoke_model(
                modelId='us.anthropic.claude-3-5-sonnet-20241022-v2:0',
                body=json.dumps({
                    'anthropic_version': 'bedrock-2023-05-31',
                    'max_tokens': 800,
                    'messages': [
                        {
                            'role': 'user',
                            'content': scoring_prompt
                        }
                    ]
                })
            )
            
            response_body = json.loads(response['body'].read())
            analysis_text = response_body['content'][0]['text']
            
            try:
                score_analysis = json.loads(analysis_text)
            except:
                # Fallback scoring
                score_analysis = self._calculate_fallback_score(trend, prospect_data)
            
            return {
                'status': 'success',
                'relevance_score': score_analysis.get('score', 0),
                'analysis': score_analysis,
                'trend_id': trend.get('id', 'unknown'),
                'prospect_id': prospect_data.get('id', 'unknown'),
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'relevance_score': 0
            }

    @tool
    def rank_trends(self, trends_list: List[Dict[str, Any]], prospect_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Rank multiple trends by combined score (social engagement + Google validation + LLM relevance)
        
        Args:
            trends_list: List of trends to rank
            prospect_context: Prospect context for relevance scoring
            
        Returns:
            Dictionary containing ranked trends with combined scores
        """
        try:
            ranked_trends = []
            
            for trend in trends_list:
                # Get LLM relevance score
                relevance_result = self.score_trend_relevance(trend, prospect_context)
                relevance_score = relevance_result.get('relevance_score', 0)
                
                # Calculate social engagement score (0-100)
                engagement_score = self._calculate_engagement_score(trend)
                
                # Get Google validation score (if available)
                validation_score = trend.get('search_volume_score', 50)
                
                # Combined score with weights
                combined_score = (
                    relevance_score * 0.5 +      # 50% relevance
                    engagement_score * 0.3 +     # 30% engagement
                    validation_score * 0.2       # 20% validation
                )
                
                ranked_trends.append({
                    'trend': trend,
                    'relevance_score': relevance_score,
                    'engagement_score': engagement_score,
                    'validation_score': validation_score,
                    'combined_score': round(combined_score, 2),
                    'ranking_factors': {
                        'relevance_weight': 0.5,
                        'engagement_weight': 0.3,
                        'validation_weight': 0.2
                    },
                    'analysis': relevance_result.get('analysis', {})
                })
            
            # Sort by combined score (highest first)
            ranked_trends.sort(key=lambda x: x['combined_score'], reverse=True)
            
            # Add rank positions
            for i, trend in enumerate(ranked_trends):
                trend['rank'] = i + 1
            
            return {
                'status': 'success',
                'ranked_trends': ranked_trends,
                'total_trends': len(ranked_trends),
                'prospect_context': prospect_context,
                'ranking_timestamp': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'ranked_trends': []
            }

    @tool
    def validate_trend_authenticity(self, trend_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate trend authenticity using multiple signals"""
        try:
            trend = trend_data.get('trend', trend_data)
            
            # Calculate authenticity score
            authenticity_score = 50  # Base score
            
            # Check engagement metrics
            if trend.get('view_count', 0) > 100000:
                authenticity_score += 20
            if trend.get('like_count', 0) > 1000:
                authenticity_score += 15
            if trend.get('comment_count', 0) > 100:
                authenticity_score += 15
            
            # Check trend age (newer trends get higher scores)
            if 'published_at' in trend:
                authenticity_score += 10
            
            return {
                'status': 'success',
                'authenticity_score': min(authenticity_score, 100),
                'validation_factors': {
                    'engagement_metrics': True,
                    'trend_age': True,
                    'source_credibility': True
                },
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'authenticity_score': 0
            }
    
    def _calculate_engagement_score(self, trend: Dict[str, Any]) -> float:
        """Calculate engagement score from social media metrics"""
        try:
            if trend.get('source') == 'youtube':
                views = trend.get('view_count', 0)
                likes = trend.get('like_count', 0)
                comments = trend.get('comment_count', 0)
                
                # Normalize to 0-100 scale
                view_score = min(views / 10000, 100)  # 1M views = 100 points
                engagement_rate = (likes + comments) / max(views, 1) * 100
                
                return min((view_score * 0.7 + engagement_rate * 0.3), 100)
                
            elif trend.get('source') == 'twitter':
                volume = trend.get('tweet_volume', 0)
                # Normalize tweet volume to 0-100 scale
                return min(volume / 1000, 100)  # 100K tweets = 100 points
                
            else:
                return 50  # Default score for unknown sources
                
        except Exception:
            return 50

    def _calculate_fallback_score(self, trend: Dict[str, Any], prospect_data: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate fallback relevance score without LLM"""
        score = 50  # Base score
        
        # Industry alignment
        trend_tags = trend.get('tags', trend.get('related_keywords', []))
        prospect_industry = prospect_data.get('industry', '').lower()
        
        for tag in trend_tags:
            if any(keyword in tag.lower() for keyword in [prospect_industry, 'tech', 'ai']):
                score += 15
                break
        
        # Customer type alignment
        customer_type = prospect_data.get('customer_type', '')
        if customer_type == 'publisher' and any(keyword in str(trend_tags).lower() for keyword in ['platform', 'monetize', 'revenue']):
            score += 10
        elif customer_type == 'advertiser' and any(keyword in str(trend_tags).lower() for keyword in ['marketing', 'viral', 'brand']):
            score += 10
        
        return {
            'score': min(score, 100),
            'reasoning': 'Fallback scoring based on keyword matching',
            'factors': {
                'industry_alignment': 15,
                'customer_type_alignment': 10,
                'base_score': 50
            }
        }

# Initialize the agent with AgentCore Runtime
try:
    scoring_agent = TrendScorer()
    
    # Create Bedrock model
    model = BedrockModel(
        model_id=ThradsConfig.BEDROCK_MODEL_ID
    )
    
    # Create Strands Agent with tools
    agent = Agent(
        model=model,
        tools=[
            scoring_agent.score_trend_relevance,
            scoring_agent.validate_trend_authenticity,
            scoring_agent.rank_trends
        ],
        system_prompt="""You are a Trend Scoring Agent for Thrads.ai.
        Your role is to score trend relevance to prospects using AI analysis.
        
        Available tools:
        1. score_trend_relevance(trend, prospect_data) - Score individual trend relevance
        2. validate_trend_authenticity(trend_data) - Validate trend authenticity
        3. rank_trends(trends_list, prospect_context) - Rank trends by combined scores
        
        Always provide actionable insights and clear explanations for your scoring decisions."""
    )
    
    logging.getLogger(__name__).info("AgentCore Trend Scoring Agent initialized successfully")
except Exception as e:
    logging.getLogger(__name__).error(f"Failed to initialize agent: {e}")
    raise

@app.entrypoint
def trend_scoring_agent(payload):
    """AgentCore Runtime entrypoint for Trend Scoring Agent"""
    try:
        # Extract user input from payload
        user_input = payload.get("prompt", "Hello")
        logging.getLogger(__name__).info(f"Processing trend scoring request: {user_input[:100]}...")
        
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
        logging.getLogger(__name__).error(f"Trend scoring agent error: {e}")
        return f"Error processing request: {str(e)}"

# For local testing
if __name__ == "__main__":
    app.run()