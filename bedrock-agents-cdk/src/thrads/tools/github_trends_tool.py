"""
GitHub Trends Collection Tool
Singular purpose: Collect trending repositories from GitHub API
"""

import requests
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Optional
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import ThradsConfig

logger = logging.getLogger(__name__)

@tool
def collect_github_trends(
    prospect_category: str, 
    timeframe: str = "daily", 
    language: str = None, 
    max_results: int = 20
) -> Dict[str, Any]:
    """
    Collect trending repositories from GitHub API
    
    Args:
        prospect_category: Industry category for trends (used for topic filtering)
        timeframe: Time period for trends (daily, weekly, monthly)
        language: Programming language filter (JavaScript, Python, TypeScript, etc.)
        max_results: Maximum number of repositories to return
        
    Returns:
        Dictionary with trending repositories
    """
    if timeframe not in ['daily', 'weekly', 'monthly']:
        raise ValueError(f"Invalid timeframe: {timeframe}. Must be daily, weekly, or monthly")
    
    if max_results > 100:
        max_results = 100  # GitHub API practical limit
    
    try:
        # Calculate date range based on timeframe
        date_range = _get_date_range(timeframe)
        
        # Build search query
        search_query = _build_search_query(prospect_category, language, date_range)
        
        # Get GitHub API token (optional but recommended for higher rate limits)
        api_token = ThradsConfig.get_api_key('github')
        
        headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'Thrads-Lead-Gen-Bot/1.0'
        }
        
        if api_token:
            headers['Authorization'] = f'token {api_token}'
        
        params = {
            'q': search_query,
            'sort': 'stars',
            'order': 'desc',
            'per_page': min(max_results, 100)
        }
        
        response = requests.get(
            'https://api.github.com/search/repositories',
            headers=headers,
            params=params,
            timeout=15
        )
        
        # Handle rate limiting
        if response.status_code == 403:
            rate_limit_remaining = response.headers.get('X-RateLimit-Remaining', '0')
            if rate_limit_remaining == '0':
                reset_time = response.headers.get('X-RateLimit-Reset', '')
                return {
                    'status': 'error',
                    'error_code': 'RATE_LIMITED',
                    'message': f'GitHub API rate limit exceeded. Reset time: {reset_time}',
                    'trends': []
                }
        
        if response.status_code == 401:
            return {
                'status': 'error',
                'error_code': 'UNAUTHORIZED',
                'message': 'GitHub API token is invalid. Check GITHUB_API_TOKEN configuration.',
                'trends': []
            }
        
        if response.status_code != 200:
            raise RuntimeError(f"GitHub API error: {response.status_code} - {response.text}")
        
        response_data = response.json()
        
        if 'items' not in response_data:
            raise RuntimeError("Invalid GitHub API response format")
        
        # Process repositories
        trends = []
        for repo in response_data['items']:
            trend_data = _process_repository(repo, prospect_category, timeframe)
            if trend_data:
                trends.append(trend_data)
        
        # Sort by relevance score (combination of stars, recency, and category relevance)
        trends = sorted(trends, key=lambda x: x.get('relevance_score', 0), reverse=True)
        
        return {
            'status': 'success',
            'trends': trends[:max_results],
            'total_count': len(trends),
            'prospect_category': prospect_category,
            'timeframe': timeframe,
            'language': language,
            'source': 'github_api',
            'rate_limit_remaining': response.headers.get('X-RateLimit-Remaining', 'unknown'),
            'collected_at': datetime.now(timezone.utc).isoformat()
        }
        
    except requests.RequestException as e:
        logger.error(f"GitHub API request failed: {e}")
        return {
            'status': 'error',
            'error_code': 'REQUEST_FAILED',
            'message': f'GitHub API request failed: {str(e)}',
            'trends': []
        }
    except Exception as e:
        logger.error(f"Unexpected error in GitHub trends collection: {e}")
        return {
            'status': 'error',
            'error_code': 'UNKNOWN_ERROR',
            'message': f'Unexpected error: {str(e)}',
            'trends': []
        }

def _get_date_range(timeframe: str) -> str:
    """Get date range string for GitHub API query based on timeframe"""
    now = datetime.now(timezone.utc)
    
    if timeframe == "daily":
        date_threshold = now - timedelta(days=1)
    elif timeframe == "weekly":
        date_threshold = now - timedelta(weeks=1)
    elif timeframe == "monthly":
        date_threshold = now - timedelta(days=30)
    else:
        date_threshold = now - timedelta(days=1)
    
    return date_threshold.strftime('%Y-%m-%d')

def _build_search_query(category: str, language: str, date_range: str) -> str:
    """Build GitHub search query based on parameters"""
    query_parts = []
    
    # Add date filter for trending repositories
    query_parts.append(f"created:>{date_range}")
    
    # Add language filter if specified
    if language:
        query_parts.append(f"language:{language}")
    
    # Add category-specific keywords and topics
    category_keywords = _get_category_keywords(category)
    if category_keywords:
        # Use topic search for better relevance
        topic_queries = [f"topic:{keyword}" for keyword in category_keywords[:3]]
        if topic_queries:
            query_parts.append("(" + " OR ".join(topic_queries) + ")")
    
    # Add minimum stars filter to focus on quality repositories
    query_parts.append("stars:>=10")
    
    return " ".join(query_parts)

def _get_category_keywords(category: str) -> List[str]:
    """Get relevant keywords/topics for a category"""
    category_mapping = {
        'ai': ['artificial-intelligence', 'machine-learning', 'deep-learning', 'ai', 'ml', 'neural-networks'],
        'tech': ['api', 'framework', 'library', 'developer-tools', 'backend', 'frontend'],
        'developer-tools': ['cli', 'developer-tools', 'productivity', 'automation', 'devops', 'tools'],
        'marketing': ['marketing', 'analytics', 'social-media', 'email-marketing', 'seo', 'growth'],
        'consumer-apps': ['mobile', 'webapp', 'consumer', 'social', 'entertainment', 'lifestyle'],
        'e-commerce': ['ecommerce', 'payment', 'shopping', 'retail', 'marketplace', 'commerce'],
        'fintech': ['fintech', 'blockchain', 'cryptocurrency', 'finance', 'banking', 'payment'],
        'saas': ['saas', 'business', 'productivity', 'workflow', 'collaboration', 'enterprise'],
        'security': ['security', 'cybersecurity', 'encryption', 'authentication', 'privacy', 'vulnerability'],
        'data': ['data-science', 'analytics', 'visualization', 'database', 'big-data', 'etl'],
        'cloud': ['cloud', 'aws', 'azure', 'kubernetes', 'docker', 'microservices'],
        'iot': ['iot', 'hardware', 'embedded', 'sensors', 'automation', 'robotics']
    }
    
    # Get keywords for specific category or use general tech keywords
    keywords = category_mapping.get(category.lower(), category_mapping['tech'])
    return keywords

def _process_repository(repo: Dict[str, Any], category: str, timeframe: str) -> Optional[Dict[str, Any]]:
    """Process a single repository and extract relevant information"""
    try:
        # Calculate relevance score
        relevance_score = _calculate_relevance_score(repo, category, timeframe)
        
        # Extract topics (GitHub topics are good indicators of tech trends)
        topics = repo.get('topics', [])
        
        # Clean and sanitize description
        description = _sanitize_string(repo.get('description') or '')
        
        # Determine if this represents an emerging tech trend
        is_emerging_trend = _is_emerging_trend(repo, topics, timeframe)
        
        return {
            'id': f"github_{repo['id']}",
            'name': _sanitize_string(repo.get('name', '')),
            'full_name': _sanitize_string(repo.get('full_name', '')),
            'description': description,
            'stars_count': repo.get('stargazers_count', 0),
            'language': repo.get('language', ''),
            'topics': topics[:10],  # Limit topics to avoid noise
            'url': repo.get('html_url', ''),
            'created_at': repo.get('created_at', ''),
            'updated_at': repo.get('updated_at', ''),
            'pushed_at': repo.get('pushed_at', ''),
            'forks_count': repo.get('forks_count', 0),
            'watchers_count': repo.get('watchers_count', 0),
            'open_issues_count': repo.get('open_issues_count', 0),
            'owner': {
                'login': repo.get('owner', {}).get('login', ''),
                'type': repo.get('owner', {}).get('type', '')
            },
            'license': repo.get('license', {}).get('name', '') if repo.get('license') else '',
            'relevance_score': relevance_score,
            'is_emerging_trend': is_emerging_trend,
            'category_match': category.lower(),
            'source': 'github',
            'timeframe': timeframe
        }
        
    except Exception as e:
        logger.warning(f"Error processing repository {repo.get('name', 'unknown')}: {e}")
        return None

def _calculate_relevance_score(repo: Dict[str, Any], category: str, timeframe: str) -> float:
    """Calculate relevance score for a repository based on multiple factors"""
    score = 0.0
    
    # Base score from stars (normalized to 0-40 points)
    stars = repo.get('stargazers_count', 0)
    star_score = min(stars / 100, 40)  # Cap at 40 points
    score += star_score
    
    # Recency bonus (0-20 points)
    created_at = repo.get('created_at', '')
    if created_at:
        try:
            created_date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            days_old = (datetime.now(timezone.utc) - created_date).days
            
            if timeframe == 'daily' and days_old <= 1:
                score += 20
            elif timeframe == 'weekly' and days_old <= 7:
                score += 15
            elif timeframe == 'monthly' and days_old <= 30:
                score += 10
        except:
            pass
    
    # Activity score (0-15 points)
    forks = repo.get('forks_count', 0)
    activity_score = min((forks * 0.5 + stars * 0.1) / 10, 15)
    score += activity_score
    
    # Category relevance (0-25 points)
    category_keywords = _get_category_keywords(category)
    topics = repo.get('topics', [])
    description = (repo.get('description') or '').lower()
    name = (repo.get('name') or '').lower()
    
    keyword_matches = 0
    for keyword in category_keywords:
        if (keyword.lower() in topics or 
            keyword.lower() in description or 
            keyword.lower() in name):
            keyword_matches += 1
    
    category_score = min(keyword_matches * 5, 25)
    score += category_score
    
    return round(score, 2)

def _is_emerging_trend(repo: Dict[str, Any], topics: List[str], timeframe: str) -> bool:
    """Determine if repository represents an emerging technology trend"""
    # Emerging tech indicators
    emerging_keywords = [
        'ai', 'artificial-intelligence', 'machine-learning', 'deep-learning',
        'blockchain', 'web3', 'cryptocurrency', 'defi',
        'quantum', 'edge-computing', 'serverless',
        'webassembly', 'rust', 'go', 'deno',
        'kubernetes', 'docker', 'microservices',
        'iot', 'edge-ai', 'computer-vision',
        'nlp', 'gpt', 'transformer', 'llm',
        'zero-knowledge', 'privacy', 'homomorphic',
        'metaverse', 'ar', 'vr', 'xr'
    ]
    
    # Check if repository is recent (important for trends)
    is_recent = False
    created_at = repo.get('created_at', '')
    if created_at:
        try:
            created_date = datetime.fromisoformat(created_at.replace('Z', '+00:00'))
            days_old = (datetime.now(timezone.utc) - created_date).days
            
            if timeframe == 'daily':
                is_recent = days_old <= 3
            elif timeframe == 'weekly':
                is_recent = days_old <= 14
            else:  # monthly
                is_recent = days_old <= 60
        except:
            pass
    
    # Check for emerging tech keywords in topics, description, or name
    repo_text = ' '.join([
        ' '.join(topics),
        repo.get('description', '').lower(),
        repo.get('name', '').lower()
    ])
    
    has_emerging_keywords = any(keyword in repo_text for keyword in emerging_keywords)
    
    # High growth indicators
    stars = repo.get('stargazers_count', 0)
    forks = repo.get('forks_count', 0)
    has_growth_indicators = stars >= 50 or forks >= 10
    
    return is_recent and (has_emerging_keywords or has_growth_indicators)

def _sanitize_string(text: str) -> str:
    """Sanitize string input"""
    if not isinstance(text, str):
        return ''
    import re
    # Remove potentially dangerous characters and limit length
    cleaned = re.sub(r'[<>"\'\/\\]', '', text)
    return cleaned[:500]