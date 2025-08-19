"""
YouTube Trends Collection Tool
Singular purpose: Collect trending videos from YouTube API
"""

import requests
import logging
from datetime import datetime, timezone
from typing import Dict, Any
from strands import tool
from config import ThradsConfig

logger = logging.getLogger(__name__)

@tool
def collect_youtube_trends(prospect_category: str, region: str = "US", max_results: int = 10) -> Dict[str, Any]:
    """
    Collect trending videos from YouTube API
    
    Args:
        prospect_category: Industry category for trends
        region: Geographic region
        
    Returns:
        Dictionary with trending videos
    """
    if region not in ['US', 'GB', 'CA', 'AU']:
        raise ValueError(f"Invalid region: {region}")
    
    api_key = ThradsConfig.get_api_key('youtube')
    if not api_key:
        raise RuntimeError("YouTube API key not configured")
    
    category_id = _map_category_to_youtube_id(prospect_category)
    
    params = {
        'part': 'snippet,statistics',
        'chart': 'mostPopular',
        'regionCode': region,
        'categoryId': category_id,
        'maxResults': min(max_results, 50),  # YouTube API limit
        'key': api_key
    }
    
    response = requests.get(
        'https://www.googleapis.com/youtube/v3/videos',
        params=params,
        timeout=10
    )
    
    if response.status_code != 200:
        raise RuntimeError(f"YouTube API error: {response.status_code}")
    
    response_data = response.json()
    if 'items' not in response_data:
        raise RuntimeError("Invalid YouTube API response")
    
    trends = []
    for item in response_data['items']:
        snippet = item.get('snippet', {})
        stats = item.get('statistics', {})
        
        trends.append({
            'id': item['id'],
            'title': _sanitize_string(snippet.get('title', '')),
            'channel': _sanitize_string(snippet.get('channelTitle', '')),
            'view_count': int(stats.get('viewCount', 0)),
            'like_count': int(stats.get('likeCount', 0)),
            'comment_count': int(stats.get('commentCount', 0)),
            'published_at': snippet.get('publishedAt', ''),
            'description': _sanitize_string(snippet.get('description', ''))[:500],
            'tags': snippet.get('tags', [])[:10],
            'source': 'youtube'
        })
    
    return {
        'status': 'success',
        'trends': trends,
        'total_count': len(trends),
        'prospect_category': prospect_category,
        'region': region,
        'source': 'youtube_api'
    }

def _map_category_to_youtube_id(category: str) -> str:
    """Map category to YouTube category ID"""
    mapping = {
        'tech': '28',
        'ai': '28',
        'developer-tools': '28',
        'marketing': '22',
        'consumer-apps': '24',
        'e-commerce': '22'
    }
    return mapping.get(category.lower(), '28')

def _sanitize_string(text: str) -> str:
    """Sanitize string input"""
    if not isinstance(text, str):
        return ''
    import re
    return re.sub(r'[<>"\'\/\\]', '', text)[:500]