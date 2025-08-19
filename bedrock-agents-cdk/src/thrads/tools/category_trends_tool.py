"""
Category Trends Tool
Singular purpose: Collect industry-specific trending topics
"""

import requests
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
def collect_category_trends(category: str, customer_type: str, region: str = "US") -> Dict[str, Any]:
    """
    Collect industry-specific trending topics
    
    Args:
        category: Industry category (e.g., "SaaS Tools", "E-commerce")
        customer_type: "publisher" or "advertiser"
        region: Geographic region
        
    Returns:
        Dictionary with category-specific trends
    """
    if not category:
        raise ValueError("Category is required")
    
    if customer_type not in ['publisher', 'advertiser']:
        raise ValueError("Invalid customer_type")
    
    try:
        from ddgs import DDGS
        
        # Build search query based on customer type and category
        if customer_type == 'publisher':
            search_terms = f"{category} platform monetization advertising revenue trends"
        else:  # advertiser
            search_terms = f"{category} marketing campaigns advertising trends viral content"
        
        # Add regional context
        if region != "US":
            search_terms += f" {region}"
        
        ddgs = DDGS()
        search_results = list(ddgs.text(search_terms, max_results=10))
        
        # Extract trending topics with content analysis
        trends = []
        for i, result in enumerate(search_results):
            # Analyze URL content for richer data
            url = result.get('href', '')
            content_analysis = _analyze_trend_content(url, result.get('title', ''))
            
            trend = {
                'id': f"category_{category.lower().replace(' ', '_')}_{i}",
                'title': _clean_title(result.get('title', '')),
                'description': _clean_description(result.get('body', '')),
                'url': url,
                'source': 'category_search',
                'category': category,
                'customer_type': customer_type,
                'region': region,
                'relevance_score': _calculate_relevance_score(result, category, customer_type),
                'collected_at': datetime.now(timezone.utc).isoformat(),
                # Enhanced content data
                'content_summary': content_analysis.get('ai_summary', ''),
                'key_insights': content_analysis.get('key_points', []),
                'content_analyzed': content_analysis.get('status') == 'success'
            }
            
            if trend['relevance_score'] > 30:  # Only include relevant trends
                trends.append(trend)
        
        # Sort by relevance score
        trends.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return {
            'status': 'success',
            'trends': trends[:8],  # Top 8 most relevant
            'total_count': len(trends),
            'category': category,
            'customer_type': customer_type,
            'region': region,
            'source': 'category_trends'
        }
        
    except Exception as e:
        logger.error(f"Category trends collection failed: {e}")
        return {
            'status': 'error',
            'error': str(e),
            'trends': [],
            'category': category,
            'customer_type': customer_type
        }

def _clean_title(title: str) -> str:
    """Clean and format title"""
    if not title:
        return ''
    
    # Remove common prefixes and clean up
    title = title.replace('...', '').strip()
    return title[:100]  # Limit length

def _clean_description(description: str) -> str:
    """Clean and format description"""
    if not description:
        return ''
    
    # Take first sentence or first 200 characters
    sentences = description.split('.')
    if sentences and len(sentences[0]) > 20:
        return sentences[0].strip() + '.'
    
    return description[:200].strip()

def _analyze_trend_content(url: str, title: str) -> Dict[str, Any]:
    """Analyze trend content from URL using content analyzer tool"""
    if not url or not url.startswith('http'):
        return {"status": "error", "error": "Invalid URL"}
    
    try:
        # Import and use the content analyzer tool
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).parent))
        
        from content_analyzer_tool import analyze_url_content
        result = analyze_url_content(url, title)
        
        logger.info(f"Content analysis for {url}: {result.get('status', 'unknown')}")
        
        # Return structured response
        if result.get('status') == 'success':
            return {
                'status': 'success',
                'ai_summary': result.get('ai_summary', ''),
                'key_points': result.get('key_points', []),
                'content_length': result.get('content_length', 0)
            }
        else:
            return {
                'status': 'error',
                'error': result.get('error', 'Content analysis failed'),
                'ai_summary': '',
                'key_points': []
            }
            
    except Exception as e:
        logger.warning(f"Content analysis failed for {url}: {e}")
        return {
            'status': 'error',
            'error': str(e),
            'ai_summary': '',
            'key_points': []
        }

def _calculate_relevance_score(result: Dict[str, Any], category: str, customer_type: str) -> int:
    """Calculate relevance score for trend"""
    score = 0
    text = f"{result.get('title', '')} {result.get('body', '')}".lower()
    
    # Category relevance
    category_keywords = category.lower().split()
    for keyword in category_keywords:
        if keyword in text:
            score += 20
    
    # Customer type relevance
    if customer_type == 'publisher':
        publisher_keywords = ['monetization', 'revenue', 'advertising', 'platform', 'ads']
        for keyword in publisher_keywords:
            if keyword in text:
                score += 15
    else:  # advertiser
        advertiser_keywords = ['marketing', 'campaign', 'brand', 'viral', 'engagement']
        for keyword in advertiser_keywords:
            if keyword in text:
                score += 15
    
    # Trending indicators
    trending_keywords = ['trending', 'viral', 'popular', 'hot', 'breaking', 'latest']
    for keyword in trending_keywords:
        if keyword in text:
            score += 10
    
    # Recency indicators
    recent_keywords = ['2024', '2025', 'new', 'recent', 'latest', 'now']
    for keyword in recent_keywords:
        if keyword in text:
            score += 5
    
    return min(score, 100)  # Cap at 100