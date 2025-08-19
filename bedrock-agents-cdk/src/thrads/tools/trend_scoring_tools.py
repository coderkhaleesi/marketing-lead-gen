"""
Trend Scoring Tools for Swarm Agents
Direct tool implementations for trend analysis and scoring
"""

import json
import boto3
import logging
from datetime import datetime, timezone
from typing import Dict, List, Any
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import ThradsConfig

logger = logging.getLogger(__name__)

# Initialize AWS clients at module level
session = boto3.Session(profile_name=ThradsConfig.AWS_PROFILE)
bedrock_client = session.client('bedrock-runtime', region_name=ThradsConfig.BEDROCK_REGION)

@tool
def score_trend_relevance(trend: Dict[str, Any], prospect: Dict[str, Any], customer_type: str) -> Dict[str, Any]:
    """
    Score trend relevance to prospect using Bedrock AI analysis
    
    Args:
        trend: Trend data to score
        prospect: Prospect information for context
        customer_type: "publisher" or "advertiser"
        
    Returns:
        Dictionary with relevance score and reasoning
        
    Raises:
        ValueError: If required data missing
        RuntimeError: If Bedrock API fails
    """
    if not trend or not prospect:
        raise ValueError("Both trend and prospect data are required")
    
    if customer_type not in ['publisher', 'advertiser']:
        raise ValueError(f"Invalid customer_type: {customer_type}")
    
    # Use Bedrock Converse API with tool calling for structured response
    tool_config = {
        "tools": [
            {
                "toolSpec": {
                    "name": "score_relevance",
                    "description": "Score trend relevance to prospect",
                    "inputSchema": {
                        "json": {
                            "type": "object",
                            "properties": {
                                "relevance_score": {
                                    "type": "integer",
                                    "minimum": 0,
                                    "maximum": 100,
                                    "description": "Overall relevance score (0-100)"
                                },
                                "reasoning": {
                                    "type": "string",
                                    "description": "Detailed explanation of the score"
                                },
                                "recommendation": {
                                    "type": "string",
                                    "enum": ["use", "skip", "monitor"],
                                    "description": "Recommendation for this trend"
                                }
                            },
                            "required": ["relevance_score", "reasoning", "recommendation"]
                        }
                    }
                }
            }
        ]
    }
    
    system_message = f"""Analyze trend relevance for Thrads.ai campaigns.
    
    TREND: {trend.get('title', trend.get('name', 'Unknown'))} (Source: {trend.get('source', 'Unknown')})
    PROSPECT: {prospect.get('name', 'Unknown')} - {prospect.get('industry', 'Unknown')} ({customer_type})
    
    SCORING CRITERIA:
    1. Industry Alignment (0-30): How well does trend align with prospect's industry?
    2. Audience Overlap (0-25): Does trend's audience match prospect's target market?
    3. Brand Safety (0-20): Is trend appropriate for professional marketing?
    4. Timeliness (0-15): Is trend current and gaining momentum?
    5. Actionability (0-10): Can trend be leveraged for marketing campaigns?
    
    Use the score_relevance tool to provide structured scoring."""
    
    messages = [{
        "role": "user",
        "content": [{"text": "Score this trend's relevance to the prospect."}]
    }]
    
    try:
        response = bedrock_client.converse(
            modelId=ThradsConfig.BEDROCK_MODEL_ID,
            messages=messages,
            system=[{"text": system_message}],
            toolConfig=tool_config
        )
        
        output_message = response['output']['message']
        stop_reason = response['stopReason']
        
        if stop_reason == 'tool_use':
            for content in output_message['content']:
                if 'toolUse' in content:
                    tool_input = content['toolUse']['input']
                    
                    return {
                        'status': 'success',
                        'trend_id': trend.get('id', 'unknown'),
                        'prospect_id': prospect.get('id', 'unknown'),
                        'relevance_score': int(tool_input['relevance_score']),
                        'reasoning': tool_input['reasoning'],
                        'recommendation': tool_input['recommendation'],
                        'scored_at': datetime.now(timezone.utc).isoformat()
                    }
        
        raise RuntimeError("Model did not use the score_relevance tool as expected")
        
    except Exception as e:
        raise RuntimeError(f"Failed to score trend relevance with Bedrock: {e}")

@tool
def validate_trend_authenticity(trend: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate trend authenticity using AI analysis
    
    Args:
        trend: Trend data to validate
        
    Returns:
        Dictionary with authenticity validation results
        
    Raises:
        ValueError: If trend data missing
        RuntimeError: If validation fails
    """
    if not trend:
        raise ValueError("Trend data is required for validation")
    
    # Prepare validation prompt
    validation_prompt = f"""
    Validate the authenticity of this trending topic:
    
    TREND DATA:
    - Title: {trend.get('title', trend.get('name', 'Unknown'))}
    - Source: {trend.get('source', 'Unknown')}
    - Engagement: {trend.get('view_count', trend.get('tweet_volume', 0))}
    - Published: {trend.get('published_at', trend.get('created_at', 'Unknown'))}
    - Description: {trend.get('description', '')}
    
    VALIDATION CRITERIA:
    1. Engagement Authenticity (0-25): Are engagement numbers realistic for the content type?
    2. Content Quality (0-25): Is the content substantial and not spam/clickbait?
    3. Source Credibility (0-25): Is the source platform reliable and established?
    4. Trend Momentum (0-25): Does this appear to be genuine organic growth?
    
    Return JSON with:
    - authenticity_score (0-100)
    - validation_status (authentic/suspicious/fake)
    - risk_factors (list of concerns if any)
    - confidence_level (high/medium/low)
    """
    
    try:
        response = bedrock_client.invoke_model(
            modelId=ThradsConfig.BEDROCK_MODEL_ID,
            body=json.dumps({
                'anthropic_version': 'bedrock-2023-05-31',
                'max_tokens': 600,
                'messages': [
                    {
                        'role': 'user',
                        'content': validation_prompt
                    }
                ]
            })
        )
        
        response_body = json.loads(response['body'].read())
        validation_text = response_body['content'][0]['text']
        
        # Parse JSON response
        try:
            validation_result = json.loads(validation_text)
        except json.JSONDecodeError:
            validation_result = _extract_validation_from_text(validation_text)
        
        # Validate authenticity score
        authenticity_score = validation_result.get('authenticity_score', 50)
        if not isinstance(authenticity_score, (int, float)) or authenticity_score < 0 or authenticity_score > 100:
            raise ValueError(f"Invalid authenticity score: {authenticity_score}")
        
        return {
            'status': 'success',
            'trend_id': trend.get('id', 'unknown'),
            'authenticity_score': int(authenticity_score),
            'validation_status': validation_result.get('validation_status', 'suspicious'),
            'risk_factors': validation_result.get('risk_factors', []),
            'confidence_level': validation_result.get('confidence_level', 'medium'),
            'validated_at': datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        raise RuntimeError(f"Failed to validate trend authenticity: {e}")

@tool
def rank_trends_by_combined_score(scored_trends: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Rank trends by combined relevance and authenticity scores
    
    Args:
        scored_trends: List of trends with relevance and authenticity scores
        
    Returns:
        Dictionary with ranked trends
        
    Raises:
        ValueError: If scored trends data invalid
    """
    if not scored_trends:
        raise ValueError("Scored trends data is required")
    
    if not isinstance(scored_trends, list):
        raise ValueError("Scored trends must be a list")
    
    try:
        ranked_trends = []
        
        for trend in scored_trends:
            # Calculate combined score
            relevance_score = trend.get('relevance_score', 0)
            authenticity_score = trend.get('authenticity_score', 50)
            engagement_score = _calculate_engagement_score(trend)
            
            # Weighted combination: 50% relevance, 30% authenticity, 20% engagement
            combined_score = (
                relevance_score * 0.5 +
                authenticity_score * 0.3 +
                engagement_score * 0.2
            )
            
            ranked_trend = {
                'trend': trend.get('trend', trend),
                'relevance_score': relevance_score,
                'authenticity_score': authenticity_score,
                'engagement_score': engagement_score,
                'combined_score': round(combined_score, 1),
                'recommendation': trend.get('recommendation', 'monitor'),
                'validation_status': trend.get('validation_status', 'unknown')
            }
            
            ranked_trends.append(ranked_trend)
        
        # Sort by combined score (highest first)
        ranked_trends.sort(key=lambda x: x['combined_score'], reverse=True)
        
        # Add rank numbers
        for i, trend in enumerate(ranked_trends):
            trend['rank'] = i + 1
        
        return {
            'status': 'success',
            'ranked_trends': ranked_trends,
            'total_trends': len(ranked_trends),
            'top_score': ranked_trends[0]['combined_score'] if ranked_trends else 0,
            'ranking_criteria': {
                'relevance_weight': 0.5,
                'authenticity_weight': 0.3,
                'engagement_weight': 0.2
            },
            'ranked_at': datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        raise RuntimeError(f"Failed to rank trends: {e}")





def _calculate_engagement_score(trend: Dict[str, Any]) -> int:
    """Calculate engagement score based on metrics"""
    trend_data = trend.get('trend', trend)
    
    # Get engagement metrics
    view_count = trend_data.get('view_count', 0)
    tweet_volume = trend_data.get('tweet_volume', 0)
    like_count = trend_data.get('like_count', 0)
    
    # Calculate score based on engagement
    max_engagement = max(view_count, tweet_volume, like_count)
    
    if max_engagement >= 1000000:  # 1M+
        return 90
    elif max_engagement >= 500000:  # 500K+
        return 80
    elif max_engagement >= 100000:  # 100K+
        return 70
    elif max_engagement >= 50000:   # 50K+
        return 60
    elif max_engagement >= 10000:   # 10K+
        return 50
    else:
        return 30

# Create class wrapper for backward compatibility
class TrendScoringTools:
    """Backward compatibility wrapper"""
    
    def __init__(self):
        pass
    
    @property
    def score_trend_relevance(self):
        return score_trend_relevance
    
    @property
    def rank_trends_by_combined_score(self):
        return rank_trends_by_combined_score