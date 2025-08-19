#!/usr/bin/env python3
"""
Google Trends Validation Tool
Exponential backoff and throttling for real data
"""

import logging
import time
from datetime import datetime, timezone
from typing import Dict, Any, List
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import ThradsConfig

logger = logging.getLogger(__name__)

@tool
def validate_with_google_trends(trend_keywords: List[str], region: str = "US") -> Dict[str, Any]:
    """
    Validate trends using Google Trends with exponential backoff
    
    Args:
        trend_keywords: List of keywords to validate (max 3)
        region: Geographic region code (US, GB, CA, AU)
        
    Returns:
        Dictionary with validation results from real Google Trends data
    """
    # Validate inputs
    if not trend_keywords:
        return {"status": "error", "error": "No keywords provided"}
    
    # Clean and validate keywords
    clean_keywords = []
    for keyword in trend_keywords[:3]:  # Limit to 3 keywords
        if isinstance(keyword, str) and len(keyword.strip()) > 0:
            clean_keyword = keyword.strip()[:100]  # Limit length
            if len(clean_keyword) >= 2:  # Minimum length (2 chars)
                clean_keywords.append(clean_keyword)
    
    if not clean_keywords:
        return {"status": "error", "error": "No valid keywords after cleaning"}
    
    # Validate region
    valid_regions = ['US', 'GB', 'CA', 'AU', 'DE', 'FR', 'JP']
    if region not in valid_regions:
        logger.warning(f"Invalid region {region}, using US")
        region = 'US'
    
    try:
        from pytrends.request import TrendReq
        
        # Initialize pytrends with minimal parameters to avoid deprecated issues
        pytrends = TrendReq(hl='en-US', tz=360)
        
        validation_results = []
        
        for i, keyword in enumerate(clean_keywords):  # Process cleaned keywords
            # Implement exponential backoff with throttling
            max_retries = 3
            base_delay = 2  # Start with 2 seconds
            
            for attempt in range(max_retries):
                try:
                    # Add delay between requests to avoid rate limiting
                    if i > 0 or attempt > 0:
                        delay = base_delay * (2 ** attempt) + (i * 1)  # Exponential backoff + staggered requests
                        logger.info(f"Waiting {delay}s before validating '{keyword}' (attempt {attempt + 1})")
                        time.sleep(delay)
                    
                    # Build payload using pytrends 4.9.2 format
                    logger.info(f"Building payload for keyword: {keyword}, region: {region}")
                    pytrends.build_payload(
                        kw_list=[keyword], 
                        cat=0, 
                        timeframe='now 7-d',  # Use 'now 7-d' format as per docs
                        geo=region,
                        gprop=''  # Empty string for web search (default)
                    )
                    logger.info(f"Payload built successfully for {keyword}")
                    
                    # Get interest over time
                    interest_data = pytrends.interest_over_time()
                    
                    # If successful, break out of retry loop
                    break
                    
                except Exception as e:
                    error_msg = str(e).lower()
                    if '429' in error_msg or 'rate' in error_msg:
                        if attempt < max_retries - 1:
                            logger.warning(f"Rate limited on '{keyword}', retrying in {base_delay * (2 ** (attempt + 1))}s...")
                            continue
                        else:
                            logger.error(f"Max retries exceeded for '{keyword}' due to rate limiting")
                            raise e
                    else:
                        logger.error(f"Non-rate-limit error for '{keyword}': {e}")
                        raise e
            
            try:
                if not interest_data.empty:
                    # Calculate validation metrics
                    avg_interest = interest_data[keyword].mean()
                    max_interest = interest_data[keyword].max()
                    trend_direction = _calculate_trend_direction(interest_data[keyword])
                    
                    validation_result = {
                        'keyword': keyword,
                        'is_trending': avg_interest > 20,
                        'average_interest': float(avg_interest),
                        'peak_interest': float(max_interest),
                        'trend_direction': trend_direction,
                        'validation_score': _calculate_validation_score(avg_interest, max_interest, trend_direction),
                        'region': region,
                        'validated_at': datetime.now(timezone.utc).isoformat(),
                        'attempts': attempt + 1
                    }
                else:
                    validation_result = {
                        'keyword': keyword,
                        'is_trending': False,
                        'average_interest': 0.0,
                        'peak_interest': 0.0,
                        'trend_direction': 'no_data',
                        'validation_score': 0,
                        'region': region,
                        'validated_at': datetime.now(timezone.utc).isoformat(),
                        'attempts': attempt + 1
                    }
                
                validation_results.append(validation_result)
                logger.info(f"Successfully validated '{keyword}' after {attempt + 1} attempts")
                
            except Exception as e:
                logger.error(f"Processing error for '{keyword}': {e}")
                validation_results.append({
                    'keyword': keyword,
                    'is_trending': False,
                    'validation_score': 0,
                    'error': str(e),
                    'validated_at': datetime.now(timezone.utc).isoformat(),
                    'attempts': attempt + 1
                })
        
        # Calculate overall validation summary
        successful_validations = [r for r in validation_results if 'error' not in r]
        trending_count = sum(1 for result in successful_validations if result.get('is_trending', False))
        avg_validation_score = sum(result.get('validation_score', 0) for result in successful_validations) / len(successful_validations) if successful_validations else 0
        
        return {
            'status': 'success',
            'validation_results': validation_results,
            'summary': {
                'total_keywords': len(clean_keywords),
                'validated_keywords': len(successful_validations),
                'failed_keywords': len(validation_results) - len(successful_validations),
                'trending_keywords': trending_count,
                'average_validation_score': round(avg_validation_score, 2),
                'validation_timestamp': datetime.now(timezone.utc).isoformat()
            },
            'region': region,
            'throttling_applied': True
        }
        
    except Exception as e:
        logger.error(f"Google Trends validation failed: {e}")
        return {
            'status': 'error',
            'error': str(e),
            'validation_results': [],
            'region': region,
            'total_keywords': len(trend_keywords)
        }

def _calculate_trend_direction(interest_series) -> str:
    """Calculate trend direction from interest data"""
    if len(interest_series) < 2:
        return 'insufficient_data'
    
    # Compare first half vs second half
    mid_point = len(interest_series) // 2
    first_half_avg = interest_series[:mid_point].mean()
    second_half_avg = interest_series[mid_point:].mean()
    
    if second_half_avg > first_half_avg * 1.2:
        return 'rising'
    elif second_half_avg < first_half_avg * 0.8:
        return 'declining'
    else:
        return 'stable'

def _calculate_validation_score(avg_interest: float, max_interest: float, trend_direction: str) -> int:
    """Calculate overall validation score"""
    score = 0
    
    # Base score from average interest
    if avg_interest > 50:
        score += 40
    elif avg_interest > 20:
        score += 25
    elif avg_interest > 10:
        score += 15
    
    # Bonus for peak interest
    if max_interest > 80:
        score += 30
    elif max_interest > 50:
        score += 20
    elif max_interest > 30:
        score += 10
    
    # Trend direction bonus
    if trend_direction == 'rising':
        score += 20
    elif trend_direction == 'stable':
        score += 10
    
    return min(score, 100)  # Cap at 100