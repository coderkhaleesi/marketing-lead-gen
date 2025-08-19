"""
Twitter Trends Collection Tool
"""

import json
import requests
import logging
from datetime import datetime, timezone
from typing import Dict, Any
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import ThradsConfig

logger = logging.getLogger(__name__)

@tool
def collect_twitter_trends(region: str = "US") -> Dict[str, Any]:
    """
    Collect trending topics from Twitter/X API
    
    Args:
        region: Geographic region for trends
        
    Returns:
        Dictionary with trending topics
    """
    api_key = ThradsConfig.get_api_key('twitter')
    if not api_key:
        return {
            'status': 'disabled',
            'message': 'Twitter API disabled - not required for core functionality',
            'trends': [],
            'region': region,
            'source': 'twitter_disabled'
        }
    
    try:
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        woeid_map = {'US': 23424977, 'UK': 23424975, 'CA': 23424775, 'AU': 23424748}
        woeid = woeid_map.get(region, 23424977)
        
        response = requests.get(
            f'https://api.twitter.com/1.1/trends/place.json?id={woeid}',
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 401:
            return {
                'status': 'error',
                'error_code': 'UNAUTHORIZED',
                'message': 'Twitter API bearer token is invalid or expired. Check TWITTER_BEARER_TOKEN configuration.',
                'trends': []
            }
        elif response.status_code == 403:
            return {
                'status': 'error',
                'error_code': 'FORBIDDEN',
                'message': 'Twitter API access denied. Account needs elevated access level. Visit https://developer.twitter.com/en/docs/projects/overview',
                'trends': []
            }
        elif response.status_code == 429:
            return {
                'status': 'error',
                'error_code': 'RATE_LIMITED',
                'message': 'Twitter API rate limit exceeded. Wait 15 minutes before retrying.',
                'trends': []
            }
        elif response.status_code != 200:
            return {
                'status': 'error',
                'error_code': f'HTTP_{response.status_code}',
                'message': f'Twitter API error: {response.text}',
                'trends': []
            }
        
        response_data = response.json()
        if not response_data or not response_data[0].get('trends'):
            raise RuntimeError("Invalid response format from Twitter API")
        
        trends = []
        for trend in response_data[0]['trends'][:10]:
            trends.append({
                'id': f"twitter_{trend['name'].replace('#', '').replace(' ', '_')}",
                'name': trend['name'],
                'tweet_volume': trend.get('tweet_volume', 0) or 0,
                'url': trend.get('url', ''),
                'source': 'twitter',
                'region': region,
                'collected_at': datetime.now(timezone.utc).isoformat()
            })
        
        return {
            'status': 'success',
            'trends': trends,
            'total_count': len(trends),
            'region': region,
            'source': 'twitter_api'
        }
        
    except requests.RequestException as e:
        raise RuntimeError(f"Twitter API request failed: {e}")
    except requests.exceptions.Timeout:
        return {
            'status': 'error',
            'error_code': 'TIMEOUT',
            'message': 'Twitter API request timed out after 10 seconds',
            'trends': []
        }
    except requests.exceptions.ConnectionError:
        return {
            'status': 'error',
            'error_code': 'CONNECTION_ERROR',
            'message': 'Cannot connect to Twitter API. Check internet connection.',
            'trends': []
        }
    except Exception as e:
        return {
            'status': 'error',
            'error_code': 'UNKNOWN_ERROR',
            'message': f'Twitter API unexpected error: {str(e)}',
            'trends': []
        }