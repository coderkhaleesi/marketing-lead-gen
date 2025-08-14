"""
Example configuration for Thrads.ai prototype
Copy this file to config.py and update with your API keys
"""

import os
from typing import Dict, Any, Optional

class ThradsConfig:
    """Centralized configuration for all Thrads components"""
    
    # Model Configuration
    BEDROCK_MODEL_ID = "eu.anthropic.claude-3-7-sonnet-20250219-v1:0"
    BEDROCK_REGION = "eu-west-1"
    
    # AWS Configuration
    AWS_REGION = os.environ.get("AWS_REGION", "eu-west-1")
    
    # DynamoDB Tables
    TRENDS_TABLE = os.environ.get("TRENDS_TABLE", "thrads-trends")
    PROSPECTS_TABLE = os.environ.get("PROSPECTS_TABLE", "thrads-prospects")
    EMAIL_CAMPAIGNS_TABLE = os.environ.get("EMAIL_CAMPAIGNS_TABLE", "thrads-email-campaigns")
    
    # S3 Buckets
    BRAND_KNOWLEDGE_BUCKET = os.environ.get("BRAND_KNOWLEDGE_BUCKET", "thrads-brand-knowledge")
    
    # API Rate Limits
    PRODUCTHUNT_RATE_LIMIT = 60  # requests per minute
    YOUTUBE_RATE_LIMIT = 100
    TWITTER_RATE_LIMIT = 15
    
    # Processing Limits
    MAX_PROSPECTS_PER_REQUEST = 20
    MAX_TRENDS_PER_REQUEST = 50
    MIN_TREND_SCORE = 20
    
    # Logging
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    
    # Security Settings
    MIN_KEYWORD_LENGTH = 3
    MAX_KEYWORD_LENGTH = 100
    
    @classmethod
    def get_bedrock_config(cls) -> Dict[str, Any]:
        """Get Bedrock model configuration"""
        return {
            "model_id": cls.BEDROCK_MODEL_ID,
            "region": cls.BEDROCK_REGION
        }
    
    @classmethod
    def get_dynamodb_config(cls) -> Dict[str, str]:
        """Get DynamoDB table configuration"""
        return {
            "trends": cls.TRENDS_TABLE,
            "prospects": cls.PROSPECTS_TABLE,
            "campaigns": cls.EMAIL_CAMPAIGNS_TABLE
        }
    
    @classmethod
    def get_api_key(cls, service: str) -> Optional[str]:
        """Get API key from environment variables"""
        key_map = {
            'producthunt': 'PRODUCTHUNT_API_KEY',
            'youtube': 'YOUTUBE_API_KEY', 
            'twitter': 'TWITTER_BEARER_TOKEN'
        }
        
        return os.environ.get(key_map.get(service, ''), None)