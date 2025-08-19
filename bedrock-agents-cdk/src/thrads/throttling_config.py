#!/usr/bin/env python3
"""
Throttling Configuration for Parallel Operations
Centralized rate limiting and backoff settings
"""

from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class ThrottlingConfig:
    """Throttling configuration for different services"""
    
    # ProductHunt API
    PRODUCTHUNT_MAX_CONCURRENT = 2
    PRODUCTHUNT_BASE_DELAY = 1.0
    PRODUCTHUNT_MAX_RETRIES = 3
    PRODUCTHUNT_BACKOFF_FACTOR = 2.0
    
    # YouTube API
    YOUTUBE_MAX_CONCURRENT = 3
    YOUTUBE_BASE_DELAY = 0.5
    YOUTUBE_MAX_RETRIES = 3
    YOUTUBE_BACKOFF_FACTOR = 1.5
    
    # Twitter API
    TWITTER_MAX_CONCURRENT = 2
    TWITTER_BASE_DELAY = 2.0
    TWITTER_MAX_RETRIES = 4
    TWITTER_BACKOFF_FACTOR = 2.0
    
    # Google Trends
    GOOGLE_TRENDS_MAX_CONCURRENT = 1
    GOOGLE_TRENDS_BASE_DELAY = 5.0
    GOOGLE_TRENDS_MAX_RETRIES = 3
    GOOGLE_TRENDS_BACKOFF_FACTOR = 2.0
    
    # Content Analysis
    CONTENT_ANALYSIS_MAX_CONCURRENT = 5
    CONTENT_ANALYSIS_BASE_DELAY = 0.5
    CONTENT_ANALYSIS_MAX_RETRIES = 2
    CONTENT_ANALYSIS_BACKOFF_FACTOR = 1.5
    
    # Bedrock AI
    BEDROCK_MAX_CONCURRENT = 4
    BEDROCK_BASE_DELAY = 0.3
    BEDROCK_MAX_RETRIES = 3
    BEDROCK_BACKOFF_FACTOR = 1.5
    
    @classmethod
    def get_config(cls, service: str) -> Dict[str, Any]:
        """Get throttling config for specific service"""
        configs = {
            'producthunt': {
                'max_concurrent': cls.PRODUCTHUNT_MAX_CONCURRENT,
                'base_delay': cls.PRODUCTHUNT_BASE_DELAY,
                'max_retries': cls.PRODUCTHUNT_MAX_RETRIES,
                'backoff_factor': cls.PRODUCTHUNT_BACKOFF_FACTOR
            },
            'youtube': {
                'max_concurrent': cls.YOUTUBE_MAX_CONCURRENT,
                'base_delay': cls.YOUTUBE_BASE_DELAY,
                'max_retries': cls.YOUTUBE_MAX_RETRIES,
                'backoff_factor': cls.YOUTUBE_BACKOFF_FACTOR
            },
            'twitter': {
                'max_concurrent': cls.TWITTER_MAX_CONCURRENT,
                'base_delay': cls.TWITTER_BASE_DELAY,
                'max_retries': cls.TWITTER_MAX_RETRIES,
                'backoff_factor': cls.TWITTER_BACKOFF_FACTOR
            },
            'google_trends': {
                'max_concurrent': cls.GOOGLE_TRENDS_MAX_CONCURRENT,
                'base_delay': cls.GOOGLE_TRENDS_BASE_DELAY,
                'max_retries': cls.GOOGLE_TRENDS_MAX_RETRIES,
                'backoff_factor': cls.GOOGLE_TRENDS_BACKOFF_FACTOR
            },
            'content_analysis': {
                'max_concurrent': cls.CONTENT_ANALYSIS_MAX_CONCURRENT,
                'base_delay': cls.CONTENT_ANALYSIS_BASE_DELAY,
                'max_retries': cls.CONTENT_ANALYSIS_MAX_RETRIES,
                'backoff_factor': cls.CONTENT_ANALYSIS_BACKOFF_FACTOR
            },
            'bedrock': {
                'max_concurrent': cls.BEDROCK_MAX_CONCURRENT,
                'base_delay': cls.BEDROCK_BASE_DELAY,
                'max_retries': cls.BEDROCK_MAX_RETRIES,
                'backoff_factor': cls.BEDROCK_BACKOFF_FACTOR
            }
        }
        
        return configs.get(service, {
            'max_concurrent': 2,
            'base_delay': 1.0,
            'max_retries': 3,
            'backoff_factor': 2.0
        })

# Global throttling instance
throttling = ThrottlingConfig()