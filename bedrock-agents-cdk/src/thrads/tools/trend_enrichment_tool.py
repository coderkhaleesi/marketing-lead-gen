"""
Trend Enrichment Tool
"""

import logging
from datetime import datetime, timezone
from typing import Dict, Any
from strands import tool

logger = logging.getLogger(__name__)

@tool
def enrich_trend_with_context(trend: Dict[str, Any]) -> Dict[str, Any]:
    """
    Enrich trend data with additional context and metadata
    
    Args:
        trend: Trend data to enrich
        
    Returns:
        Dictionary with enriched trend data
    """
    try:
        enriched_trend = trend.copy()
        
        # Add engagement score
        view_count = trend.get('view_count', 0)
        tweet_volume = trend.get('tweet_volume', 0)
        like_count = trend.get('like_count', 0)
        
        max_engagement = max(view_count, tweet_volume, like_count)
        engagement_score = _calculate_engagement_tier(max_engagement)
        
        # Add trend velocity
        velocity = _estimate_trend_velocity(trend)
        
        # Add content category
        category = _categorize_trend_content(trend)
        
        enriched_trend.update({
            'engagement_score': engagement_score,
            'trend_velocity': velocity,
            'content_category': category,
            'enrichment_timestamp': datetime.now(timezone.utc).isoformat(),
            'enrichment_version': '1.0'
        })
        
        return {
            'status': 'success',
            'enriched_trend': enriched_trend,
            'enrichment_applied': ['engagement_score', 'trend_velocity', 'content_category']
        }
        
    except Exception as e:
        raise RuntimeError(f"Failed to enrich trend data: {e}")

def _calculate_engagement_tier(engagement: int) -> str:
    """Calculate engagement tier"""
    if engagement >= 1000000:
        return 'viral'
    elif engagement >= 100000:
        return 'high'
    elif engagement >= 10000:
        return 'medium'
    else:
        return 'low'

def _estimate_trend_velocity(trend: Dict[str, Any]) -> str:
    """Estimate trend growth velocity"""
    engagement = max(
        trend.get('view_count', 0),
        trend.get('tweet_volume', 0),
        trend.get('like_count', 0)
    )
    
    if engagement >= 500000:
        return 'explosive'
    elif engagement >= 100000:
        return 'fast'
    elif engagement >= 10000:
        return 'moderate'
    else:
        return 'slow'

def _categorize_trend_content(trend: Dict[str, Any]) -> str:
    """Categorize trend content type"""
    title = trend.get('title', trend.get('name', '')).lower()
    description = trend.get('description', '').lower()
    text = f"{title} {description}"
    
    if any(word in text for word in ['tech', 'ai', 'software', 'app']):
        return 'technology'
    elif any(word in text for word in ['business', 'startup', 'company']):
        return 'business'
    elif any(word in text for word in ['entertainment', 'music', 'movie']):
        return 'entertainment'
    elif any(word in text for word in ['news', 'politics', 'world']):
        return 'news'
    else:
        return 'general'