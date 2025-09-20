"""
Reddit Trends Collection Tool
Using PRAW to collect trending content from specific subreddits for lead generation
"""

from config import ThradsConfig
import praw
import logging
import time
from datetime import datetime, timezone
from typing import Dict, Any, List
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

logger = logging.getLogger(__name__)


@tool
def collect_reddit_trends(category: str = "marketing", region: str = "US", max_results: int = 10) -> Dict[str, Any]:
    """
    Collect trending posts from relevant subreddits

    Args:
        category: Category to focus on (determines subreddit selection)
        region: Geographic region (for future geo-filtering if needed)
        max_results: Maximum number of posts to collect per subreddit

    Returns:
        Dictionary with trending posts from Reddit
    """
    try:
        logger.info(
            f"Collecting Reddit trends | category={category} region={region} max_results={max_results}")
        # Get Reddit API credentials
        client_id = ThradsConfig.get_api_key('reddit_client_id')
        client_secret = ThradsConfig.get_api_key('reddit_client_secret')
        user_agent = ThradsConfig.get_api_key('reddit_user_agent')

        if not all([client_id, client_secret, user_agent]):
            logger.info(
                "Reddit collection disabled: missing REDDIT_CLIENT_ID/SECRET/USER_AGENT")
            return {
                'status': 'disabled',
                'message': 'Reddit API credentials not configured - not required for core functionality',
                'trends': [],
                'category': category,
                'region': region,
                'source': 'reddit_disabled'
            }

        # Initialize Reddit instance
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )

        # Map categories to relevant subreddits
        subreddits = _get_subreddits_for_category(category)

        all_trends = []

        for subreddit_name in subreddits:
            try:
                subreddit_trends = _collect_from_subreddit(
                    reddit, subreddit_name, max_results // len(subreddits) + 1
                )
                all_trends.extend(subreddit_trends)

                # Add delay to respect rate limits
                time.sleep(1)

            except Exception as e:
                logger.warning(
                    f"Error collecting from r/{subreddit_name}: {e}")
                continue

        # Sort by score and limit results
        all_trends.sort(key=lambda x: x.get('score', 0), reverse=True)
        all_trends = all_trends[:max_results]

        result = {
            'status': 'success',
            'trends': all_trends,
            'total_count': len(all_trends),
            'category': category,
            'region': region,
            'source': 'reddit_api',
            'subreddits_queried': subreddits,
            'collected_at': datetime.now(timezone.utc).isoformat()
        }
        logger.info(
            f"Reddit trends collected | total={result['total_count']} subreddits={subreddits}")
        return result

    except praw.exceptions.RedditAPIException as e:
        return {
            'status': 'error',
            'error_code': 'REDDIT_API_ERROR',
            'message': f'Reddit API error: {str(e)}',
            'trends': [],
            'category': category,
            'region': region
        }
    except praw.exceptions.RedditException as e:
        return {
            'status': 'error',
            'error_code': 'REDDIT_ERROR',
            'message': f'Reddit error: {str(e)}',
            'trends': [],
            'category': category,
            'region': region
        }
    except Exception as e:
        logger.error(f"Reddit trends collection failed: {e}")
        return {
            'status': 'error',
            'error_code': 'UNKNOWN_ERROR',
            'message': f'Unexpected error: {str(e)}',
            'trends': [],
            'category': category,
            'region': region
        }


def _get_subreddits_for_category(category: str) -> List[str]:
    """
    Map categories to relevant subreddits for lead generation
    """
    category_subreddits = {
        'marketing': ['marketing', 'digitalmarketing', 'entrepreneur', 'startups'],
        'saas': ['saas', 'entrepreneur', 'startups', 'webdev'],
        'ai': ['MachineLearning', 'artificial', 'startups', 'entrepreneur'],
        'tech': ['technology', 'webdev', 'startups', 'entrepreneur'],
        'startup': ['startups', 'entrepreneur', 'marketing', 'saas'],
        'webdev': ['webdev', 'programming', 'startups', 'entrepreneur'],
        'ecommerce': ['ecommerce', 'marketing', 'entrepreneur', 'startups'],
        'default': ['startups', 'entrepreneur', 'marketing', 'saas', 'webdev']
    }

    return category_subreddits.get(category.lower(), category_subreddits['default'])


def _collect_from_subreddit(reddit: praw.Reddit, subreddit_name: str, limit: int) -> List[Dict[str, Any]]:
    """
    Collect trending posts from a specific subreddit
    """
    try:
        subreddit = reddit.subreddit(subreddit_name)
        trends = []

        # Collect from both "hot" and "rising" to get trending content
        post_collections = [
            ('hot', subreddit.hot(limit=limit//2 + 1)),
            ('rising', subreddit.rising(limit=limit//2 + 1))
        ]

        for collection_type, posts in post_collections:
            for post in posts:
                # Skip stickied posts as they're not organic trends
                if post.stickied:
                    continue

                trend_data = {
                    'id': f"reddit_{post.id}",
                    'title': _sanitize_string(post.title),
                    'score': post.score,
                    'upvote_ratio': post.upvote_ratio,
                    'num_comments': post.num_comments,
                    'created_utc': post.created_utc,
                    'created_at': datetime.fromtimestamp(post.created_utc, tz=timezone.utc).isoformat(),
                    'subreddit': subreddit_name,
                    'url': post.url,
                    'permalink': f"https://reddit.com{post.permalink}",
                    'author': str(post.author) if post.author else '[deleted]',
                    'selftext': _sanitize_string(post.selftext)[:500] if post.selftext else '',
                    'is_self': post.is_self,
                    'collection_type': collection_type,
                    'source': 'reddit',
                    'domain': post.domain if hasattr(post, 'domain') else '',
                    'flair_text': post.link_flair_text if post.link_flair_text else ''
                }

                # If it's a link post pointing to an external probable article, analyze content
                try:
                    if not post.is_self and post.url and _is_probable_article_url(post.url):
                        from .content_analyzer_tool import analyze_url_content
                        analysis = analyze_url_content(
                            post.url, trend_data['title'])
                        if isinstance(analysis, dict) and analysis.get('status') == 'success':
                            trend_data['content_summary'] = analysis.get(
                                'ai_summary', '')
                            trend_data['key_insights'] = analysis.get(
                                'key_points', [])
                            trend_data['content_analyzed'] = True
                        else:
                            trend_data['content_analyzed'] = False
                    else:
                        trend_data['content_analyzed'] = False
                except Exception as e:
                    logger.debug(
                        f"Content analysis failed for Reddit url {post.url}: {e}")
                    trend_data['content_analyzed'] = False

                trends.append(trend_data)

        return trends

    except praw.exceptions.RedditAPIException as e:
        if "private" in str(e).lower():
            logger.warning(
                f"Subreddit r/{subreddit_name} is private or banned")
        else:
            logger.error(f"Reddit API error for r/{subreddit_name}: {e}")
        return []
    except Exception as e:
        logger.error(f"Error collecting from r/{subreddit_name}: {e}")
        return []


def _sanitize_string(text: str) -> str:
    """Sanitize string input to prevent issues"""
    if not isinstance(text, str):
        return ''

    # Remove potentially problematic characters
    import re
    # Remove HTML tags, control characters, and limit length
    text = re.sub(r'<[^>]+>', '', text)  # Remove HTML tags
    text = re.sub(r'[<>"\'\/\\]', '', text)  # Remove dangerous characters
    # Replace newlines and tabs with spaces
    text = re.sub(r'[\r\n\t]+', ' ', text)
    text = text.strip()

    return text[:1000]  # Limit length


def _is_probable_article_url(url: str) -> bool:
    """Heuristic to check if a URL likely points to an article/content page."""
    try:
        import urllib.parse as up
        parsed = up.urlparse(url)
        if not parsed.scheme.startswith('http'):
            return False
        # Ignore internal reddit links
        if parsed.netloc.endswith('reddit.com') or parsed.netloc.endswith('redd.it'):
            return False
        path = parsed.path.lower()
        excluded_exts = ('.pdf', '.zip', '.exe', '.dmg', '.apk',
                         '.jpg', '.jpeg', '.png', '.gif', '.svg', '.mp4', '.mov')
        if any(path.endswith(ext) for ext in excluded_exts):
            return False
        keywords = ('/news/', '/blog/', '/post/',
                    '/article/', '/stories/', '/202', '/20')
        return any(kw in path for kw in keywords) or (path.count('/') >= 2 and len(path) > 16)
    except Exception:
        return False


@tool
def get_reddit_subreddit_info(subreddit_name: str) -> Dict[str, Any]:
    """
    Get information about a specific subreddit

    Args:
        subreddit_name: Name of the subreddit

    Returns:
        Dictionary with subreddit information
    """
    try:
        client_id = ThradsConfig.get_api_key('reddit_client_id')
        client_secret = ThradsConfig.get_api_key('reddit_client_secret')
        user_agent = ThradsConfig.get_api_key('reddit_user_agent')

        if not all([client_id, client_secret, user_agent]):
            return {
                'status': 'disabled',
                'message': 'Reddit API credentials not configured'
            }

        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )

        subreddit = reddit.subreddit(subreddit_name)

        return {
            'status': 'success',
            'name': subreddit.display_name,
            'title': subreddit.title,
            'description': subreddit.public_description[:500],
            'subscribers': subreddit.subscribers,
            'active_users': subreddit.accounts_active,
            'created_utc': subreddit.created_utc,
            'over18': subreddit.over18,
            'url': f"https://reddit.com/r/{subreddit.display_name}"
        }

    except Exception as e:
        return {
            'status': 'error',
            'error': str(e),
            'subreddit': subreddit_name
        }
