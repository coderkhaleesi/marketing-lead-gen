"""
Data Persistence Tool
Save data to DynamoDB (production) or local files (development) with proper structure for better retrieval
"""

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any
from strands import tool
from config import ThradsConfig
from pathlib import Path

logger = logging.getLogger(__name__)

def _load_local_data(file_path: str) -> List[Dict]:
    """Load data from local JSON file"""
    try:
        if Path(file_path).exists():
            with open(file_path, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        logger.warning(f"Could not load data from {file_path}: {e}")
        return []

def _save_local_data(file_path: str, data: List[Dict]) -> None:
    """Save data to local JSON file"""
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2, default=str)

@tool
def save_prospects_data(prospects: List[Dict[str, Any]], session_id: str) -> Dict[str, Any]:
    """
    Save prospects to DynamoDB (production) or local files (development)

    Args:
        prospects: List of prospect data
        session_id: Session identifier

    Returns:
        Dictionary with save results
    """
    if not prospects or not session_id:
        return {'status': 'error', 'message': 'Prospects and session_id required'}

    try:
        saved_count = 0

        if ThradsConfig.IS_DEVELOPMENT:
            # Development mode: Save to local JSON file
            file_path = ThradsConfig.get_storage_path('prospects')
            existing_data = _load_local_data(file_path)

            for i, prospect in enumerate(prospects):
                # Skip prospects with empty names
                name = str(prospect.get('name', '')).strip()
                if not name:
                    continue

                prospect_id = f"{session_id}_prospect_{i+1}"
                item = {
                    'prospect_id': prospect_id,
                    'session_id': session_id,
                    'name': name,
                    'customer_type': str(prospect.get('customer_type', '')),
                    'category': str(prospect.get('category', '')),
                    'tagline': str(prospect.get('tagline', ''))[:200],
                    'description': str(prospect.get('description', ''))[:500],
                    'website': str(prospect.get('website', '')),
                    'votes': int(float(str(prospect.get('votes', 0)))),
                    'industry': str(prospect.get('industry', '')),
                    'location': str(prospect.get('location', '')),
                    'discovery_timestamp': datetime.now(timezone.utc).isoformat(),
                    'ttl': int((datetime.now() + timedelta(days=30)).timestamp())
                }
                existing_data.append(item)
                saved_count += 1

            _save_local_data(file_path, existing_data)
            logger.info(f"Saved {saved_count} prospects to local file: {file_path}")

        else:
            # Production mode: Save to DynamoDB
            import boto3
            session = boto3.Session(profile_name=ThradsConfig.AWS_PROFILE)
            dynamodb = session.resource('dynamodb', region_name=ThradsConfig.AWS_REGION)
            table = dynamodb.Table(ThradsConfig.PROSPECTS_TABLE)

            with table.batch_writer() as batch:
                for i, prospect in enumerate(prospects):
                    prospect_id = f"{session_id}_prospect_{i+1}"

                    # Skip prospects with empty names
                    name = str(prospect.get('name', '')).strip()
                    if not name:
                        continue

                    item = {
                        'prospect_id': prospect_id,  # Primary key
                        'session_id': session_id,
                        'name': name,
                        'customer_type': str(prospect.get('customer_type', '')),
                        'category': str(prospect.get('category', '')),
                        'tagline': str(prospect.get('tagline', ''))[:200],
                        'description': str(prospect.get('description', ''))[:500],
                        'website': str(prospect.get('website', '')),
                        'votes': int(float(str(prospect.get('votes', 0)))),
                        'industry': str(prospect.get('industry', '')),
                        'location': str(prospect.get('location', '')),
                        'discovery_timestamp': datetime.now(timezone.utc).isoformat(),
                        'ttl': int((datetime.now() + timedelta(days=30)).timestamp())
                    }

                    batch.put_item(Item=item)
                    saved_count += 1

        return {
            'status': 'success',
            'message': f'Saved {saved_count} prospects individually',
            'session_id': session_id,
            'saved_count': saved_count
        }

    except Exception as e:
        logger.error(f"Failed to save prospects: {e}")
        return {'status': 'error', 'message': str(e)}

@tool
def save_trends_data(trends: List[Dict[str, Any]], session_id: str, source: str) -> Dict[str, Any]:
    """
    Save trends to DynamoDB (production) or local files (development)

    Args:
        trends: List of trend data
        session_id: Session identifier
        source: Source of trends

    Returns:
        Dictionary with save results
    """
    if not trends or not session_id or not source:
        return {'status': 'error', 'message': 'Trends, session_id, and source required'}

    try:
        saved_count = 0

        if ThradsConfig.IS_DEVELOPMENT:
            # Development mode: Save to local JSON file
            file_path = ThradsConfig.get_storage_path('trends')
            existing_data = _load_local_data(file_path)

            for i, trend in enumerate(trends):
                trend_id = f"{session_id}_{source}_trend_{i+1}"

                item = {
                    'trend_id': trend_id,
                    'session_id': session_id,
                    'name': str(trend.get('title', trend.get('name', ''))),
                    'source': str(source),
                    'category': str(trend.get('category', '')),
                    'description': str(trend.get('description', ''))[:500],
                    'url': str(trend.get('url', '')),
                    'relevance_score': int(float(str(trend.get('relevance_score', 0)))),
                    'view_count': int(float(str(trend.get('view_count', 0)))),
                    'customer_type': str(trend.get('customer_type', '')),
                    'region': str(trend.get('region', '')),
                    # Enhanced content fields
                    'content_summary': str(trend.get('content_summary', ''))[:1000],
                    'key_insights': json.dumps(trend.get('key_insights', [])),
                    'content_analyzed': bool(trend.get('content_analyzed', False)),
                    'collected_at': datetime.now(timezone.utc).isoformat(),
                    'ttl': int((datetime.now() + timedelta(days=7)).timestamp())
                }
                existing_data.append(item)
                saved_count += 1

            _save_local_data(file_path, existing_data)
            logger.info(f"Saved {saved_count} trends from {source} to local file: {file_path}")

        else:
            # Production mode: Save to DynamoDB
            import boto3
            session = boto3.Session(profile_name=ThradsConfig.AWS_PROFILE)
            dynamodb = session.resource('dynamodb', region_name=ThradsConfig.AWS_REGION)
            table = dynamodb.Table(ThradsConfig.TRENDS_TABLE)

            with table.batch_writer() as batch:
                for i, trend in enumerate(trends):
                    trend_id = f"{session_id}_{source}_trend_{i+1}"

                    item = {
                        'trend_id': trend_id,  # Primary key
                        'session_id': session_id,
                        'name': str(trend.get('title', trend.get('name', ''))),
                        'source': str(source),
                        'category': str(trend.get('category', '')),
                        'description': str(trend.get('description', ''))[:500],
                        'url': str(trend.get('url', '')),
                        'relevance_score': int(float(str(trend.get('relevance_score', 0)))),
                        'view_count': int(float(str(trend.get('view_count', 0)))),
                        'customer_type': str(trend.get('customer_type', '')),
                        'region': str(trend.get('region', '')),
                        # Enhanced content fields
                        'content_summary': str(trend.get('content_summary', ''))[:1000],
                        'key_insights': json.dumps(trend.get('key_insights', [])),
                        'content_analyzed': bool(trend.get('content_analyzed', False)),
                        'collected_at': datetime.now(timezone.utc).isoformat(),
                        'ttl': int((datetime.now() + timedelta(days=7)).timestamp())
                    }

                    batch.put_item(Item=item)
                    saved_count += 1

        return {
            'status': 'success',
            'message': f'Saved {saved_count} trends individually from {source}',
            'session_id': session_id,
            'saved_count': saved_count
        }

    except Exception as e:
        logger.error(f"Failed to save trends: {e}")
        return {'status': 'error', 'message': str(e)}

@tool
def save_email_campaign_data(email_data: Dict[str, Any], session_id: str) -> Dict[str, Any]:
    """
    Save email campaign to DynamoDB (production) or local files (development)

    Args:
        email_data: Email campaign data
        session_id: Session identifier

    Returns:
        Dictionary with save results
    """
    if not email_data or not session_id:
        return {'status': 'error', 'message': 'Email data and session_id required'}

    try:
        email_id = f"{session_id}_email_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        item = {
            'email_id': email_id,
            'session_id': session_id,
            'subject_line': str(email_data.get('subject_line', ''))[:200],
            'email_body': str(email_data.get('email_body', ''))[:5000],
            'prospect_name': str(email_data.get('prospect_name', '')),
            'customer_type': str(email_data.get('customer_type', '')),
            'trends_used': int(email_data.get('trends_used', 0)) if not isinstance(email_data.get('trends_used', 0), list) else len(email_data.get('trends_used', [])),
            'email_type': str(email_data.get('email_type', 'thrads_pitch')),
            'generation_timestamp': datetime.now(timezone.utc).isoformat(),
            'ttl': int((datetime.now() + timedelta(days=30)).timestamp())
        }

        if ThradsConfig.IS_DEVELOPMENT:
            # Development mode: Save to local JSON file
            file_path = ThradsConfig.get_storage_path('campaigns')
            existing_data = _load_local_data(file_path)
            existing_data.append(item)
            _save_local_data(file_path, existing_data)
            logger.info(f"Saved email campaign to local file: {file_path}")

        else:
            # Production mode: Save to DynamoDB
            import boto3
            session = boto3.Session(profile_name=ThradsConfig.AWS_PROFILE)
            dynamodb = session.resource('dynamodb', region_name=ThradsConfig.AWS_REGION)
            table = dynamodb.Table(ThradsConfig.EMAIL_CAMPAIGNS_TABLE)
            table.put_item(Item=item)

        return {
            'status': 'success',
            'message': 'Email campaign saved successfully',
            'email_id': email_id,
            'session_id': session_id
        }

    except Exception as e:
        logger.error(f"Failed to save email campaign: {e}")
        return {'status': 'error', 'message': str(e)}