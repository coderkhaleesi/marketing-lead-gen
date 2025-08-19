"""
Thrads.ai Configuration
Single source of truth for all configuration settings
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
env_path = Path(__file__).parent / '.env'
load_dotenv(dotenv_path=env_path)

class ThradsConfig:
    """Centralized configuration following Python best practices"""
    
    # Environment
    ENVIRONMENT = os.getenv('THRADS_ENVIRONMENT', 'development')
    
    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'eu-west-1')
    AWS_PROFILE = os.getenv('AWS_PROFILE', 'isengard-development')
    
    # Bedrock Model Configuration with regional auto-selection
    def _get_regional_model_id():
        region = os.getenv('AWS_REGION', 'us-east-1')
        if region.startswith('us-'):
            return 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'
        elif region.startswith('eu-'):
            return 'eu.anthropic.claude-3-7-sonnet-20250219-v1:0'
        else:
            return 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'
    
    BEDROCK_MODEL_ID = os.getenv('BEDROCK_MODEL_ID', _get_regional_model_id())
    BEDROCK_REGION = os.getenv('BEDROCK_REGION', AWS_REGION)
    BEDROCK_MAX_TOKENS = int(os.getenv('BEDROCK_MAX_TOKENS', '2000'))
    BEDROCK_TEMPERATURE = float(os.getenv('BEDROCK_TEMPERATURE', '0.7'))
    
    # DynamoDB Tables
    TRENDS_TABLE = os.getenv('TRENDS_TABLE', f'{ENVIRONMENT}-thrads-trends')
    PROSPECTS_TABLE = os.getenv('PROSPECTS_TABLE', f'{ENVIRONMENT}-thrads-prospects')
    EMAIL_CAMPAIGNS_TABLE = os.getenv('EMAIL_CAMPAIGNS_TABLE', f'{ENVIRONMENT}-thrads-email-campaigns')
    
    # S3 Buckets
    BRAND_KNOWLEDGE_BUCKET = os.getenv('BRAND_KNOWLEDGE_BUCKET', f'{ENVIRONMENT}-thrads-brand-knowledge')
    
    # API Keys (loaded from environment/env file only - NO DEFAULTS)
    # ProductHunt API
    PRODUCTHUNT_API_KEY = os.getenv('PRODUCTHUNT_API_KEY')
    PRODUCTHUNT_API_SECRET = os.getenv('PRODUCTHUNT_API_SECRET')
    PRODUCTHUNT_TOKEN = os.getenv('PRODUCTHUNT_TOKEN')
    
    YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')
    
    # Twitter API
    TWITTER_API_KEY = os.getenv('TWITTER_API_KEY')
    TWITTER_API_SECRET = os.getenv('TWITTER_API_SECRET')
    TWITTER_BEARER_TOKEN = os.getenv('TWITTER_BEARER_TOKEN')
    TWITTER_ACCESS_TOKEN = os.getenv('TWITTER_ACCESS_TOKEN')
    TWITTER_ACCESS_TOKEN_SECRET = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
    
    # API Limits
    MAX_PROSPECTS_PER_REQUEST = int(os.getenv('MAX_PROSPECTS_PER_REQUEST', '20'))
    MAX_TRENDS_PER_REQUEST = int(os.getenv('MAX_TRENDS_PER_REQUEST', '50'))
    PRODUCTHUNT_RPM = int(os.getenv('PRODUCTHUNT_RPM', '60'))
    YOUTUBE_RPM = int(os.getenv('YOUTUBE_RPM', '100'))
    TWITTER_RPM = int(os.getenv('TWITTER_RPM', '15'))
    
    # Google Trends Rate Limiting
    GOOGLE_TRENDS_MAX_KEYWORDS = int(os.getenv('GOOGLE_TRENDS_MAX_KEYWORDS', '3'))
    GOOGLE_TRENDS_BASE_DELAY = int(os.getenv('GOOGLE_TRENDS_BASE_DELAY', '5'))
    GOOGLE_TRENDS_MAX_RETRIES = int(os.getenv('GOOGLE_TRENDS_MAX_RETRIES', '4'))
    
    # Security Settings
    MIN_KEYWORD_LENGTH = int(os.getenv('MIN_KEYWORD_LENGTH', '3'))
    MAX_KEYWORD_LENGTH = int(os.getenv('MAX_KEYWORD_LENGTH', '100'))
    MAX_EMAIL_BODY_LENGTH = int(os.getenv('MAX_EMAIL_BODY_LENGTH', '5000'))
    ENABLE_INPUT_SANITIZATION = os.getenv('ENABLE_INPUT_SANITIZATION', 'true').lower() == 'true'
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # AgentCore Configuration
    AGENTCORE_HOST = os.getenv('AGENTCORE_HOST', '127.0.0.1')
    AGENTCORE_PORT = int(os.getenv('AGENTCORE_PORT', '8080'))
    
    @classmethod
    def get_api_key(cls, service: str) -> Optional[str]:
        """Get API key for external service"""
        service_keys = {
            'producthunt': cls.PRODUCTHUNT_TOKEN,
            'producthunt_key': cls.PRODUCTHUNT_API_KEY,
            'youtube': cls.YOUTUBE_API_KEY,
            'twitter': cls.TWITTER_BEARER_TOKEN,
            'twitter_key': cls.TWITTER_API_KEY
        }
        return service_keys.get(service)
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate required configuration"""
        required_vars = [
            'AWS_REGION',
            'BEDROCK_MODEL_ID'
        ]
        
        missing_vars = []
        for var in required_vars:
            if not getattr(cls, var):
                missing_vars.append(var)
        
        if missing_vars:
            raise ValueError(f"Missing required configuration: {', '.join(missing_vars)}")
        
        return True
    
    @classmethod
    def get_table_name(cls, table_type: str) -> str:
        """Get DynamoDB table name"""
        tables = {
            'trends': cls.TRENDS_TABLE,
            'prospects': cls.PROSPECTS_TABLE,
            'campaigns': cls.EMAIL_CAMPAIGNS_TABLE
        }
        return tables.get(table_type, f'{cls.ENVIRONMENT}-thrads-{table_type}')
    
    @classmethod
    def get_s3_bucket_name(cls, bucket_type: str) -> str:
        """Get S3 bucket name"""
        return f'{cls.ENVIRONMENT}-thrads-{bucket_type}'