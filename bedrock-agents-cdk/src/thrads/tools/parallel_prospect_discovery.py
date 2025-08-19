#!/usr/bin/env python3
"""
Parallel Prospect Discovery
Concurrent prospect discovery and research with throttling
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import ThradsConfig

logger = logging.getLogger(__name__)

@tool
async def discover_prospects_parallel(
    customer_type: str,
    categories: List[str],
    max_prospects_per_category: int = 2,
    max_concurrent: int = 2
) -> Dict[str, Any]:
    """
    Discover prospects from multiple categories concurrently
    
    Args:
        customer_type: Type of customer (publisher/advertiser)
        categories: List of categories to search
        max_prospects_per_category: Max prospects per category
        max_concurrent: Maximum concurrent requests
        
    Returns:
        Dictionary with prospects from all categories
    """
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def discover_from_category(category: str) -> Dict[str, Any]:
        async with semaphore:
            try:
                # Add delay between requests
                await asyncio.sleep(2)
                
                from .producthunt_discovery_tool import discover_producthunt_prospects
                loop = asyncio.get_event_loop()
                
                result = await loop.run_in_executor(
                    None,
                    discover_producthunt_prospects,
                    customer_type,
                    category,
                    "Featured Today",
                    max_prospects_per_category
                )
                
                result['category'] = category
                return result
                
            except Exception as e:
                logger.error(f"Error discovering prospects for {category}: {e}")
                return {
                    "status": "error",
                    "error": str(e),
                    "category": category,
                    "prospects": []
                }
    
    try:
        # Execute parallel discovery
        tasks = [discover_from_category(category) for category in categories[:3]]  # Limit to 3 categories
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        all_prospects = []
        category_stats = {}
        
        for result in results:
            if isinstance(result, Exception):
                continue
            
            category = result.get('category', 'unknown')
            category_stats[category] = {
                'status': result.get('status', 'unknown'),
                'prospects_count': len(result.get('prospects', []))
            }
            
            if result.get('status') == 'success':
                prospects = result.get('prospects', [])
                all_prospects.extend(prospects)
        
        return {
            'status': 'success',
            'total_prospects': len(all_prospects),
            'prospects': all_prospects,
            'category_stats': category_stats,
            'customer_type': customer_type,
            'discovered_at': datetime.now(timezone.utc).isoformat(),
            'parallel_execution': True
        }
        
    except Exception as e:
        logger.error(f"Parallel prospect discovery failed: {e}")
        return {
            'status': 'error',
            'error': str(e),
            'customer_type': customer_type,
            'categories': categories
        }

@tool
def discover_prospects_parallel_sync(
    customer_type: str,
    categories: List[str],
    max_prospects_per_category: int = 2,
    max_concurrent: int = 2
) -> Dict[str, Any]:
    """
    Synchronous wrapper for parallel prospect discovery
    """
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            discover_prospects_parallel(customer_type, categories, max_prospects_per_category, max_concurrent)
        )
        loop.close()
        return result
    except Exception as e:
        return {
            'status': 'error',
            'error': str(e),
            'customer_type': customer_type,
            'categories': categories
        }