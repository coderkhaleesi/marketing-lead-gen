"""
Company Research Tool
Singular purpose: Research company details via internet search
"""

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
def research_company_background(company_name: str, website: str = "") -> Dict[str, Any]:
    """
    Research company details via internet search
    
    Args:
        company_name: Name of the company to research
        website: Company website URL (optional)
        
    Returns:
        Dictionary with company research data
    """
    if not company_name:
        raise ValueError("Company name is required")
    
    try:
        from ddgs import DDGS
        
        # Search for company information
        search_query = f"{company_name} company business model products services"
        if website:
            search_query += f" site:{website}"
        
        ddgs = DDGS()
        search_results = list(ddgs.text(search_query, max_results=5))
        
        # Extract key information
        company_info = {
            'name': company_name,
            'website': website,
            'business_model': _extract_business_model(search_results),
            'products_services': _extract_products_services(search_results),
            'target_market': _extract_target_market(search_results),
            'recent_news': _extract_recent_news(search_results),
            'competitive_landscape': _extract_competitors(search_results),
            'research_timestamp': datetime.now(timezone.utc).isoformat(),
            'search_results_count': len(search_results)
        }
        
        return {
            'status': 'success',
            'company_info': company_info,
            'search_query': search_query
        }
        
    except Exception as e:
        logger.error(f"Company research failed for {company_name}: {e}")
        return {
            'status': 'error',
            'error': str(e),
            'company_info': {
                'name': company_name,
                'website': website,
                'research_timestamp': datetime.now(timezone.utc).isoformat()
            }
        }

def _extract_business_model(search_results: list) -> str:
    """Extract business model from search results"""
    business_keywords = ['saas', 'subscription', 'marketplace', 'platform', 'freemium', 'b2b', 'b2c']
    
    for result in search_results:
        text = f"{result.get('title', '')} {result.get('body', '')}".lower()
        for keyword in business_keywords:
            if keyword in text:
                return keyword.upper()
    
    return 'Unknown'

def _extract_products_services(search_results: list) -> list:
    """Extract products/services from search results"""
    products = []
    product_keywords = ['product', 'service', 'platform', 'tool', 'app', 'software']
    
    for result in search_results:
        text = result.get('body', '')
        # Simple extraction - look for sentences with product keywords
        sentences = text.split('.')
        for sentence in sentences[:3]:  # First 3 sentences
            if any(keyword in sentence.lower() for keyword in product_keywords):
                products.append(sentence.strip()[:100])
    
    return products[:3]  # Top 3 products/services

def _extract_target_market(search_results: list) -> str:
    """Extract target market from search results"""
    market_keywords = {
        'developers': 'Developers',
        'businesses': 'Businesses', 
        'consumers': 'Consumers',
        'enterprises': 'Enterprise',
        'startups': 'Startups',
        'agencies': 'Agencies'
    }
    
    for result in search_results:
        text = f"{result.get('title', '')} {result.get('body', '')}".lower()
        for keyword, market in market_keywords.items():
            if keyword in text:
                return market
    
    return 'General Market'

def _extract_recent_news(search_results: list) -> list:
    """Extract recent news from search results"""
    news = []
    news_keywords = ['announced', 'launched', 'raised', 'funding', 'partnership', 'acquisition']
    
    for result in search_results:
        text = f"{result.get('title', '')} {result.get('body', '')}"
        if any(keyword in text.lower() for keyword in news_keywords):
            news.append({
                'title': result.get('title', '')[:100],
                'snippet': result.get('body', '')[:200],
                'url': result.get('href', '')
            })
    
    return news[:2]  # Top 2 news items

def _extract_competitors(search_results: list) -> list:
    """Extract competitors from search results"""
    competitors = []
    competitor_keywords = ['competitor', 'alternative', 'similar to', 'vs ', 'compared to']
    
    for result in search_results:
        text = result.get('body', '').lower()
        for keyword in competitor_keywords:
            if keyword in text:
                # Simple extraction of company names after competitor keywords
                words = text.split()
                try:
                    keyword_index = words.index(keyword.split()[0])
                    potential_competitor = words[keyword_index + 1:keyword_index + 3]
                    if potential_competitor:
                        competitors.append(' '.join(potential_competitor).title())
                except (ValueError, IndexError):
                    continue
    
    return list(set(competitors))[:3]  # Top 3 unique competitors