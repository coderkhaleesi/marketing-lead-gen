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
    IS_DEVELOPMENT = ENVIRONMENT == 'development'

    # Local storage paths for development mode
    LOCAL_DATA_DIR = Path(__file__).parent / 'local_data'
    LOCAL_LOGS_DIR = LOCAL_DATA_DIR / 'logs'
    LOCAL_DB_DIR = LOCAL_DATA_DIR / 'db'
    LOCAL_STORAGE_DIR = LOCAL_DATA_DIR / 'storage'

    # AWS Configuration
    AWS_REGION = os.getenv('AWS_REGION', 'us-west-2')
    AWS_PROFILE = os.getenv('AWS_PROFILE', 'default')

    # Bedrock Model Configuration: return region-prefixed inference profile id
    def _get_regional_model_id():
        region = os.getenv('AWS_REGION', 'us-west-2')
        if region.startswith('us-'):
            return 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'
        elif region.startswith('eu-'):
            return 'eu.anthropic.claude-3-7-sonnet-20250219-v1:0'
        elif region.startswith('ap-'):
            return 'ap.anthropic.claude-3-7-sonnet-20250219-v1:0'
        else:
            return 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'

    def _normalize_model_id_for_region(model_id: str, region: str) -> str:
        """Ensure model identifier is a region-prefixed inference profile ID.

        - If model_id is regionless (e.g., startswith 'anthropic.'), add the correct regional prefix
          based on AWS region.
        - If model_id has the wrong region prefix, rewrite it to match the configured region.
        """
        try:
            if not model_id or not isinstance(model_id, str):
                return _get_regional_model_id()

            region_prefix = 'us.'
            if region.startswith('eu-'):
                region_prefix = 'eu.'
            elif region.startswith('ap-'):
                region_prefix = 'ap.'
            elif region.startswith('us-gov-'):
                region_prefix = 'us-gov.'

            # If regionless, add prefix
            if model_id.startswith('anthropic.'):
                return region_prefix + model_id

            # If prefixed with a different region, rewrite
            for prefix in ('us.', 'eu.', 'ap.', 'us-gov.'):
                if model_id.startswith(prefix) and prefix != region_prefix:
                    return model_id.replace(prefix, region_prefix, 1)

            return model_id
        except Exception:
            # Fallback defensively
            return _get_regional_model_id()

    # Compute region-aware model id. Honor explicit env, but normalize to region.
    _raw_model_id = os.getenv('BEDROCK_MODEL_ID')
    _effective_region = os.getenv('BEDROCK_REGION', AWS_REGION)
    if _raw_model_id:
        _computed_model_id = _normalize_model_id_for_region(
            _raw_model_id, _effective_region)
    else:
        _computed_model_id = _get_regional_model_id()

    BEDROCK_MODEL_ID = _computed_model_id
    BEDROCK_REGION = _effective_region

    # Keep Strands' default model env in sync if not explicitly set
    if not os.getenv('STRANDS_MODEL_ID'):
        os.environ['STRANDS_MODEL_ID'] = BEDROCK_MODEL_ID
    BEDROCK_MAX_TOKENS = int(os.getenv('BEDROCK_MAX_TOKENS', '2000'))
    BEDROCK_TEMPERATURE = float(os.getenv('BEDROCK_TEMPERATURE', '0.7'))

    # DynamoDB Tables
    TRENDS_TABLE = os.getenv('TRENDS_TABLE', f'{ENVIRONMENT}-thrads-trends')
    PROSPECTS_TABLE = os.getenv(
        'PROSPECTS_TABLE', f'{ENVIRONMENT}-thrads-prospects')
    EMAIL_CAMPAIGNS_TABLE = os.getenv(
        'EMAIL_CAMPAIGNS_TABLE', f'{ENVIRONMENT}-thrads-email-campaigns')

    # S3 Buckets (only used in production)
    BRAND_KNOWLEDGE_BUCKET = os.getenv(
        'BRAND_KNOWLEDGE_BUCKET', f'{ENVIRONMENT}-thrads-brand-knowledge')

    # Local file storage paths for development
    LOCAL_TRENDS_FILE = LOCAL_DB_DIR / 'trends.json'
    LOCAL_PROSPECTS_FILE = LOCAL_DB_DIR / 'prospects.json'
    LOCAL_EMAIL_CAMPAIGNS_FILE = LOCAL_DB_DIR / 'email_campaigns.json'
    LOCAL_BRAND_KNOWLEDGE_DIR = LOCAL_STORAGE_DIR / 'brand_knowledge'
    LOCAL_LOG_FILE = LOCAL_LOGS_DIR / 'thrads.log'

    # API Keys (loaded from environment/env file only - NO DEFAULTS)
    # ProductHunt API
    PRODUCTHUNT_API_KEY = os.getenv('PRODUCTHUNT_API_KEY')
    PRODUCTHUNT_API_SECRET = os.getenv('PRODUCTHUNT_API_SECRET')
    PRODUCTHUNT_TOKEN = os.getenv('PRODUCTHUNT_TOKEN')

    YOUTUBE_API_KEY = os.getenv('YOUTUBE_API_KEY')

    # Reddit API
    REDDIT_CLIENT_ID = os.getenv('REDDIT_CLIENT_ID')
    REDDIT_CLIENT_SECRET = os.getenv('REDDIT_CLIENT_SECRET')
    REDDIT_USER_AGENT = os.getenv('REDDIT_USER_AGENT')

    # GitHub API
    GITHUB_API_TOKEN = os.getenv('GITHUB_API_TOKEN')

    # API Limits
    MAX_PROSPECTS_PER_REQUEST = int(
        os.getenv('MAX_PROSPECTS_PER_REQUEST', '20'))
    MAX_TRENDS_PER_REQUEST = int(os.getenv('MAX_TRENDS_PER_REQUEST', '50'))
    PRODUCTHUNT_RPM = int(os.getenv('PRODUCTHUNT_RPM', '60'))
    YOUTUBE_RPM = int(os.getenv('YOUTUBE_RPM', '100'))
    # Conservative rate limit for HN API
    HACKERNEWS_RPM = int(os.getenv('HACKERNEWS_RPM', '30'))
    # Reddit allows 60 requests per minute
    REDDIT_RPM = int(os.getenv('REDDIT_RPM', '60'))
    # 60 requests per hour for unauthenticated, 5000 for authenticated
    GITHUB_RPM = int(os.getenv('GITHUB_RPM', '60'))

    # Google Trends Rate Limiting
    GOOGLE_TRENDS_MAX_KEYWORDS = int(
        os.getenv('GOOGLE_TRENDS_MAX_KEYWORDS', '3'))
    GOOGLE_TRENDS_BASE_DELAY = int(os.getenv('GOOGLE_TRENDS_BASE_DELAY', '5'))
    GOOGLE_TRENDS_MAX_RETRIES = int(
        os.getenv('GOOGLE_TRENDS_MAX_RETRIES', '4'))

    # Security Settings
    MIN_KEYWORD_LENGTH = int(os.getenv('MIN_KEYWORD_LENGTH', '3'))
    MAX_KEYWORD_LENGTH = int(os.getenv('MAX_KEYWORD_LENGTH', '100'))
    MAX_EMAIL_BODY_LENGTH = int(os.getenv('MAX_EMAIL_BODY_LENGTH', '5000'))
    ENABLE_INPUT_SANITIZATION = os.getenv(
        'ENABLE_INPUT_SANITIZATION', 'true').lower() == 'true'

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
            'github': cls.GITHUB_API_TOKEN,
            'reddit_client_id': cls.REDDIT_CLIENT_ID,
            'reddit_client_secret': cls.REDDIT_CLIENT_SECRET,
            'reddit_user_agent': cls.REDDIT_USER_AGENT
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
            raise ValueError(
                f"Missing required configuration: {', '.join(missing_vars)}")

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

    @classmethod
    def get_storage_path(cls, storage_type: str) -> str:
        """Get storage path based on environment (local files for dev, AWS for prod)"""
        if cls.IS_DEVELOPMENT:
            cls.ensure_local_dirs()
            storage_paths = {
                'trends': str(cls.LOCAL_TRENDS_FILE),
                'prospects': str(cls.LOCAL_PROSPECTS_FILE),
                'campaigns': str(cls.LOCAL_EMAIL_CAMPAIGNS_FILE),
                'brand_knowledge': str(cls.LOCAL_BRAND_KNOWLEDGE_DIR),
                'logs': str(cls.LOCAL_LOG_FILE)
            }
            return storage_paths.get(storage_type, str(cls.LOCAL_DATA_DIR / f'{storage_type}.json'))
        else:
            # Return AWS resource names for production
            storage_paths = {
                'trends': cls.TRENDS_TABLE,
                'prospects': cls.PROSPECTS_TABLE,
                'campaigns': cls.EMAIL_CAMPAIGNS_TABLE,
                'brand_knowledge': cls.BRAND_KNOWLEDGE_BUCKET,
                'logs': 'cloudwatch'
            }
            return storage_paths.get(storage_type, f'{cls.ENVIRONMENT}-thrads-{storage_type}')

    @classmethod
    def ensure_local_dirs(cls) -> None:
        """Create local directories for development mode if they don't exist"""
        if cls.IS_DEVELOPMENT:
            for directory in [cls.LOCAL_DATA_DIR, cls.LOCAL_LOGS_DIR, cls.LOCAL_DB_DIR, cls.LOCAL_STORAGE_DIR, cls.LOCAL_BRAND_KNOWLEDGE_DIR]:
                directory.mkdir(parents=True, exist_ok=True)

    @classmethod
    def is_using_aws_resources(cls) -> bool:
        """Check if we should use AWS resources (production mode)"""
        return not cls.IS_DEVELOPMENT
