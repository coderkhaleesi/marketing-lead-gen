"""
Hacker News Trends Collection Tool
Singular purpose: Collect trending stories from Hacker News API
"""

from config import ThradsConfig
import requests
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, List, Tuple
from strands import tool
import time
import sys
from pathlib import Path
import json
import boto3
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

logger = logging.getLogger(__name__)


@tool
def collect_hackernews_trends(prospect_category: str = "", region: str = "US", max_results: int = 40) -> Dict[str, Any]:
    """
    Collect trending stories from Hacker News API

    Args:
        prospect_category: Category filter (currently not used by HN API but kept for consistency)
        region: Geographic region (kept for consistency with other tools)
        max_results: Maximum number of stories to return

    Returns:
        Dictionary with trending stories from Hacker News
    """
    try:
        logger.info(
            f"Collecting HackerNews trends | prospect_category={prospect_category} region={region} max_results={max_results}")
        # Get top stories from HN API
        top_stories_response = requests.get(
            'https://hacker-news.firebaseio.com/v0/topstories.json',
            timeout=10
        )

        if top_stories_response.status_code != 200:
            raise RuntimeError(
                f"HN API error: {top_stories_response.status_code}")

        story_ids = top_stories_response.json()
        if not story_ids:
            raise RuntimeError("No stories returned from HN API")

        # Limit to max_results and get story details
        # Get extra to filter later
        limited_story_ids = story_ids[:min(max_results * 2, 100)]
        trends = []

        # Calculate time threshold for recent posts (last 48 hours)
        time_threshold = int(
            (datetime.now(timezone.utc) - timedelta(hours=48)).timestamp())

        # Initialize Bedrock client once if a prospect category is provided
        bedrock_client = None
        if prospect_category:
            try:
                session = boto3.Session(profile_name=ThradsConfig.AWS_PROFILE)
                bedrock_client = session.client(
                    'bedrock-runtime', region_name=ThradsConfig.BEDROCK_REGION)
            except Exception as e:
                logger.warning(
                    f"Bedrock init failed; using keyword fallback: {e}")

        for story_id in limited_story_ids:
            if len(trends) >= max_results:
                break

            try:
                # Get individual story details
                story_response = requests.get(
                    f'https://hacker-news.firebaseio.com/v0/item/{story_id}.json',
                    timeout=5
                )

                if story_response.status_code != 200:
                    continue

                story = story_response.json()
                if not story or story.get('type') != 'story':
                    continue

                # Filter for recent posts with engagement
                story_time = story.get('time', 0)
                score = story.get('score', 0)
                descendants = story.get('descendants', 0)  # comment count

                # Focus on recent posts with good engagement
                if story_time < time_threshold:
                    continue

                # Require minimum engagement (score >= 10 OR comments >= 5)
                if score < 10 and descendants < 5:
                    continue

                title = _sanitize_string(story.get('title', ''))
                url = story.get('url', '')

                # Optional: analyze linked article content for specificity
                content_summary = ''
                key_points = []
                content_analyzed = False
                try:
                    if url and url.startswith('http') and _is_probable_article_url(url):
                        # Lazy import to avoid circular deps / heavy imports when not needed
                        from .content_analyzer_tool import analyze_url_content
                        analysis = analyze_url_content(url, title)
                        if isinstance(analysis, dict) and analysis.get('status') == 'success':
                            content_summary = analysis.get('ai_summary', '')
                            key_points = analysis.get('key_points', [])
                            content_analyzed = True
                except Exception as e:
                    logger.debug(
                        f"Content analysis failed for HN url {url}: {e}")

                # If category provided, check relevance first
                is_relevant = True
                relevance_reason = ""
                relevance_source = "none"
                if prospect_category:
                    is_relevant, relevance_reason, relevance_source = _is_story_relevant(
                        bedrock_client, title, url, prospect_category
                    )
                    if not is_relevant:
                        continue

                # Categorize the story type
                story_type = _categorize_story(title)

                # Calculate relevance score based on engagement and recency
                relevance_score = _calculate_relevance_score(
                    score, descendants, story_time)

                trends.append({
                    'id': f"hn_{story_id}",
                    'title': title,
                    'score': score,
                    'descendants': descendants,  # comment count
                    'time': story_time,
                    'url': url,
                    'type': story_type,
                    'author': _sanitize_string(story.get('by', '')),
                    'relevance_score': relevance_score,
                    'published_at': datetime.fromtimestamp(story_time, timezone.utc).isoformat(),
                    'source': 'hackernews',
                    'is_trending': score >= 50 or descendants >= 20,
                    # comments per upvote
                    'engagement_ratio': descendants / max(score, 1),
                    'ai_relevance': is_relevant,
                    'relevance_reason': relevance_reason,
                    'relevance_source': relevance_source,
                    'prospect_category': prospect_category,
                    # Enriched article content
                    'content_summary': content_summary,
                    'key_insights': key_points,
                    'content_analyzed': content_analyzed
                })

                # Add small delay to be respectful to HN API
                time.sleep(0.1)

            except Exception as e:
                logger.warning(f"Failed to fetch story {story_id}: {e}")
                continue

        # Sort by relevance score descending
        trends.sort(key=lambda x: x['relevance_score'], reverse=True)

        result = {
            'status': 'success',
            'trends': trends,
            'total_count': len(trends),
            'prospect_category': prospect_category,
            'region': region,
            'source': 'hackernews_api',
            'collected_at': datetime.now(timezone.utc).isoformat(),
            'filters_applied': {
                'min_hours_ago': 48,
                'min_engagement': 'score >= 10 OR comments >= 5',
                'llm_relevance_filter': bool(prospect_category)
            }
        }
        logger.info(
            f"HackerNews trends collected | total={result['total_count']} category='{prospect_category}'")
        return result

    except requests.RequestException as e:
        logger.error(f"HN API request failed: {e}")
        return {
            'status': 'error',
            'error_code': 'REQUEST_FAILED',
            'message': f'Hacker News API request failed: {str(e)}',
            'trends': [],
            'prospect_category': prospect_category,
            'region': region
        }
    except Exception as e:
        logger.error(f"HN trends collection failed: {e}")
        return {
            'status': 'error',
            'error_code': 'UNKNOWN_ERROR',
            'message': f'Hacker News trends collection failed: {str(e)}',
            'trends': [],
            'prospect_category': prospect_category,
            'region': region
        }


def _categorize_story(title: str) -> str:
    """Categorize HN story based on title"""
    title_lower = title.lower()

    if title_lower.startswith('show hn'):
        return 'show_hn'
    elif title_lower.startswith('ask hn'):
        return 'ask_hn'
    elif any(keyword in title_lower for keyword in ['launch', 'release', 'announcing', 'introducing']):
        return 'product_launch'
    elif any(keyword in title_lower for keyword in ['ai', 'machine learning', 'ml', 'llm', 'gpt']):
        return 'ai_tech'
    elif any(keyword in title_lower for keyword in ['startup', 'funding', 'raised', 'series']):
        return 'startup_news'
    elif any(keyword in title_lower for keyword in ['security', 'breach', 'hack', 'vulnerability']):
        return 'security'
    elif any(keyword in title_lower for keyword in ['programming', 'code', 'dev', 'software']):
        return 'development'
    else:
        return 'general'


def _calculate_relevance_score(score: int, descendants: int, story_time: int) -> float:
    """Calculate relevance score based on engagement and recency"""
    current_time = int(datetime.now(timezone.utc).timestamp())
    age_hours = (current_time - story_time) / 3600

    # Base score from upvotes and comments
    # Weight comments more heavily
    engagement_score = score + (descendants * 2)

    # Recency bonus (decay over 48 hours)
    recency_multiplier = max(0.1, 1 - (age_hours / 48))

    # Engagement velocity (engagement per hour)
    velocity_bonus = engagement_score / max(age_hours, 0.5)

    return round((engagement_score * recency_multiplier) + (velocity_bonus * 0.5), 2)


def _sanitize_string(text: str) -> str:
    """Sanitize string input"""
    if not isinstance(text, str):
        return ''
    import re
    # Remove potentially dangerous characters but keep more characters than other tools
    # since HN titles can have various technical symbols
    return re.sub(r'[<>"\'\\]', '', text)[:500]


@tool
def collect_hackernews_show_hn(max_results: int = 10) -> Dict[str, Any]:
    """
    Collect recent Show HN posts specifically

    Args:
        max_results: Maximum number of Show HN posts to return

    Returns:
        Dictionary with Show HN posts
    """
    try:
        # Get all trends and filter for Show HN
        all_trends = collect_hackernews_trends(max_results=100)

        if all_trends['status'] != 'success':
            return all_trends

        show_hn_trends = [
            trend for trend in all_trends['trends']
            if trend['type'] == 'show_hn'
        ][:max_results]

        return {
            'status': 'success',
            'trends': show_hn_trends,
            'total_count': len(show_hn_trends),
            'source': 'hackernews_show_hn',
            'collected_at': datetime.now(timezone.utc).isoformat()
        }

    except Exception as e:
        logger.error(f"Show HN collection failed: {e}")
        return {
            'status': 'error',
            'error_code': 'SHOW_HN_ERROR',
            'message': f'Show HN collection failed: {str(e)}',
            'trends': []
        }


@tool
def collect_hackernews_ask_hn(max_results: int = 10) -> Dict[str, Any]:
    """
    Collect recent Ask HN posts specifically

    Args:
        max_results: Maximum number of Ask HN posts to return

    Returns:
        Dictionary with Ask HN posts
    """
    try:
        # Get all trends and filter for Ask HN
        all_trends = collect_hackernews_trends(max_results=100)

        if all_trends['status'] != 'success':
            return all_trends

        ask_hn_trends = [
            trend for trend in all_trends['trends']
            if trend['type'] == 'ask_hn'
        ][:max_results]

        return {
            'status': 'success',
            'trends': ask_hn_trends,
            'total_count': len(ask_hn_trends),
            'source': 'hackernews_ask_hn',
            'collected_at': datetime.now(timezone.utc).isoformat()
        }

    except Exception as e:
        logger.error(f"Ask HN collection failed: {e}")
        return {
            'status': 'error',
            'error_code': 'ASK_HN_ERROR',
            'message': f'Ask HN collection failed: {str(e)}',
            'trends': []
        }


def _is_story_relevant(bedrock_client, title: str, url: str, prospect_category: str) -> Tuple[bool, str, str]:
    """Check relevance of a story to a prospect category via Bedrock with a keyword fallback.

    Returns (is_relevant, reason, source) where source is 'bedrock' or 'keyword_fallback'.
    """
    title_safe = title or ""
    category_safe = (prospect_category or "").strip()

    if bedrock_client is not None and category_safe:
        try:
            prompt = (
                f"Classify Hacker News story relevance for B2B prospecting.\n"
                f"Prospect category: {category_safe}\n"
                f"Story title: {title_safe}\n"
                f"URL: {url or ''}\n\n"
                "Respond ONLY with minified JSON: {\"is_relevant\": <bool>, \"reason\": \"<short>\"}"
            )

            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 100,
                "temperature": 0.0,
                "messages": [
                    {"role": "user", "content": prompt}
                ]
            })

            response = bedrock_client.invoke_model(
                modelId=ThradsConfig.BEDROCK_MODEL_ID,
                body=body
            )
            response_body = json.loads(response['body'].read())
            text = response_body['content'][0]['text']
            result = json.loads(text)
            is_rel = bool(result.get('is_relevant', False))
            reason = str(result.get('reason', '')).strip()
            return is_rel, reason, 'bedrock'
        except Exception as e:
            logger.warning(f"Bedrock relevance check failed: {e}")

    # Fallback
    is_rel_fb, reason_fb = _keyword_relevance_check(title_safe, category_safe)
    return is_rel_fb, reason_fb, 'keyword_fallback'


def _keyword_relevance_check(title: str, category: str) -> Tuple[bool, str]:
    """Simple keyword-based relevance heuristic as fallback."""
    title_l = (title or "").lower()
    cat_l = (category or "").lower()

    category_keywords = {
        'ai': ['ai', 'artificial intelligence', 'machine learning', 'ml', 'llm', 'gpt', 'deep learning'],
        'saas': ['saas', 'subscription', 'b2b software', 'cloud app', 'multi-tenant'],
        'marketing': ['marketing', 'seo', 'content', 'growth', 'email', 'campaign', 'ads', 'advertising'],
        'startup': ['startup', 'founder', 'seed', 'series a', 'funding', 'bootstrapped'],
        'webdev': ['web', 'frontend', 'backend', 'react', 'next.js', 'typescript', 'api', 'server'],
        'ecommerce': ['ecommerce', 'shopify', 'checkout', 'cart', 'conversion', 'merchant'],
        'tech': ['tech', 'technology', 'software', 'engineering', 'developer', 'programming']
    }

    keywords = category_keywords.get(cat_l)
    if not keywords:
        tokens = [t for t in cat_l.replace(
            '/', ' ').replace('-', ' ').split() if t]
        keywords = tokens

    matched = [kw for kw in keywords if kw and kw in title_l]
    if matched:
        return True, f"Matched: {', '.join(matched[:5])}"
    return False, f"No keyword match for category '{category}'"


def _is_probable_article_url(url: str) -> bool:
    """Heuristic to check if a URL likely points to an article/content page."""
    try:
        import urllib.parse as up
        parsed = up.urlparse(url)
        if not parsed.scheme.startswith('http'):
            return False
        path = parsed.path.lower()
        # Exclude binary/download and non-article assets
        excluded_exts = ('.pdf', '.zip', '.exe', '.dmg', '.apk',
                         '.jpg', '.jpeg', '.png', '.gif', '.svg', '.mp4', '.mov')
        if any(path.endswith(ext) for ext in excluded_exts):
            return False
        # Favor typical article path patterns
        keywords = ('/news/', '/blog/', '/post/',
                    '/article/', '/stories/', '/202', '/20')
        return any(kw in path for kw in keywords) or (path.count('/') >= 2 and len(path) > 16)
    except Exception:
        return False
