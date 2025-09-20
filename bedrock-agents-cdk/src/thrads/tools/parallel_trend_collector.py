#!/usr/bin/env python3
"""
Parallel Trend Collector
Concurrent trend collection from multiple sources with throttling
"""

from config import ThradsConfig
import asyncio
import aiohttp
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

logger = logging.getLogger(__name__)


async def collect_trends_parallel(
    sources: List[str],
    category: str,
    region: str = "US",
    max_concurrent: int = 3
) -> Dict[str, Any]:
    """
    Collect trends from multiple sources concurrently

    Args:
        sources: List of sources ['youtube', 'twitter', 'google_trends', 'github', 'hackernews', 'reddit']
        category: Category to search for
        region: Geographic region
        max_concurrent: Maximum concurrent requests

    Returns:
        Dictionary with trends from all sources
    """
    logger.info(
        f"Starting parallel trends collection | sources={sources} category={category} region={region} max_concurrent={max_concurrent}")
    semaphore = asyncio.Semaphore(max_concurrent)

    async def collect_from_source(source: str) -> Dict[str, Any]:
        async with semaphore:
            try:
                # Add delay between requests
                await asyncio.sleep(1)

                if source == 'youtube':
                    return await _collect_youtube_trends_async(category, region)
                elif source == 'google_trends':
                    return await _collect_google_trends_async(category, region)
                elif source == 'github':
                    return await _collect_github_trends_async(category, region)
                elif source == 'hackernews':
                    return await _collect_hackernews_trends_async(category, region)
                elif source == 'reddit':
                    return await _collect_reddit_trends_async(category, region)
                else:
                    return {"source": source, "status": "error", "error": "Unknown source"}

            except Exception as e:
                logger.error(f"Error collecting from {source}: {e}")
                return {"source": source, "status": "error", "error": str(e)}

    try:
        # Execute parallel collection
        tasks = [collect_from_source(source) for source in sources]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        all_trends = []
        source_stats = {}

        for result in results:
            if isinstance(result, Exception):
                continue

            source = result.get('source', 'unknown')
            source_stats[source] = {
                'status': result.get('status', 'unknown'),
                'trends_count': len(result.get('trends', []))
            }

            if result.get('status') == 'success':
                trends = result.get('trends', [])
                for trend in trends:
                    trend['collection_source'] = source
                    all_trends.append(trend)
            else:
                # Log disabled/error state succinctly
                err = result.get('error') or result.get('message') or 'unknown'
                logger.info(
                    f"Source '{source}' returned status={result.get('status')} details={err}")

        summary = {
            'status': 'success',
            'total_trends': len(all_trends),
            'trends': all_trends,
            'source_stats': source_stats,
            'category': category,
            'region': region,
            'collected_at': datetime.now(timezone.utc).isoformat(),
            'parallel_execution': True
        }
        logger.info(
            f"Parallel collection complete | total_trends={summary['total_trends']} source_stats={source_stats}")
        # Log each trend in a concise one-line format for traceability
        try:
            logger.info("Trends collected (detailed):")
            for trend in all_trends:
                try:
                    name = str(
                        trend.get('title', trend.get('name', ''))).strip()
                    url = str(trend.get('url', '')).strip()
                    src = trend.get('collection_source') or trend.get(
                        'source', 'unknown')
                    # Limit overly long names in logs
                    if len(name) > 160:
                        name = name[:157] + '…'
                    if url:
                        logger.info(f"- [{src}] {name} -> {url}")
                    else:
                        logger.info(f"- [{src}] {name}")
                except Exception:
                    # Be resilient to malformed trend objects
                    logger.info(f"- [unknown] {str(trend)[:200]}")
        except Exception as e:
            logger.warning(f"Failed to log detailed trends: {e}")
        return summary

    except Exception as e:
        logger.error(f"Parallel trend collection failed: {e}")
        return {
            'status': 'error',
            'error': str(e),
            'category': category,
            'region': region
        }


async def _collect_youtube_trends_async(category: str, region: str) -> Dict[str, Any]:
    """Async YouTube trends collection"""
    try:
        # Import sync function and run in executor
        from .youtube_trends_tool import collect_youtube_trends
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, collect_youtube_trends, category, region, 10)
        result['source'] = 'youtube'
        return result
    except Exception as e:
        return {"source": "youtube", "status": "error", "error": str(e)}


async def _collect_google_trends_async(category: str, region: str) -> Dict[str, Any]:
    """Async Google Trends collection"""
    try:
        from .google_validation_tool import validate_with_google_trends
        # Generate category-related keywords
        keywords = _generate_category_keywords(category)
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, validate_with_google_trends, keywords, region)

        # Convert validation results to trend format
        trends = []
        if result.get('status') == 'success':
            for validation in result.get('validation_results', []):
                trends.append({
                    'name': validation['keyword'],
                    'relevance_score': validation.get('validation_score', 0),
                    'description': f"Google Trends validation score: {validation.get('validation_score', 0)}",
                    'trending': validation.get('is_trending', False),
                    'average_interest': validation.get('average_interest', 0)
                })

        return {
            'source': 'google_trends',
            'status': 'success' if trends else 'error',
            'trends': trends
        }
    except Exception as e:
        return {"source": "google_trends", "status": "error", "error": str(e)}


async def _collect_github_trends_async(category: str, region: str) -> Dict[str, Any]:
    """Async GitHub trends collection"""
    try:
        from .github_trends_tool import collect_github_trends
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, collect_github_trends, category, "weekly", None, 20)
        result['source'] = 'github'
        return result
    except Exception as e:
        return {"source": "github", "status": "error", "error": str(e)}


async def _collect_hackernews_trends_async(category: str, region: str) -> Dict[str, Any]:
    """Async Hacker News trends collection"""
    try:
        from .hackernews_trends_tool import collect_hackernews_trends
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, collect_hackernews_trends, category, region, 20)
        result['source'] = 'hackernews'
        return result
    except Exception as e:
        return {"source": "hackernews", "status": "error", "error": str(e)}


async def _collect_reddit_trends_async(category: str, region: str) -> Dict[str, Any]:
    """Async Reddit trends collection"""
    try:
        from .reddit_trends_tool import collect_reddit_trends
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, collect_reddit_trends, category, region, 10)
        result['source'] = 'reddit'
        return result
    except Exception as e:
        return {"source": "reddit", "status": "error", "error": str(e)}


def _generate_category_keywords(category: str) -> List[str]:
    """Generate keywords based on category"""
    category_keywords = {
        "AI Tools & APIs": ["artificial intelligence", "machine learning", "AI API"],
        "Cloud Services": ["cloud computing", "cloud storage", "SaaS"],
        "Developer Tools": ["developer tools", "programming", "code editor"],
        "E-commerce": ["ecommerce", "online shopping", "retail"],
        "Marketing": ["digital marketing", "advertising", "social media"]
    }

    return category_keywords.get(category, [category.lower()])


@tool
def collect_trends_parallel_sync(
    sources: List[str],
    category: str,
    region: str = "US",
    max_concurrent: int = 3
) -> Dict[str, Any]:
    """
    Synchronous wrapper for parallel trend collection
    """
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            collect_trends_parallel(sources, category, region, max_concurrent)
        )
        loop.close()
        return result
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e),
            'category': category,
            'region': region
        }
