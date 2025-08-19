"""
Email Generation Tools for Swarm Agents
Direct tool implementations with structured responses
"""

import json
import boto3
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import ThradsConfig

logger = logging.getLogger(__name__)

# Initialize AWS clients at module level
session = boto3.Session(profile_name=ThradsConfig.AWS_PROFILE)
bedrock_client = session.client('bedrock-runtime', region_name=ThradsConfig.BEDROCK_REGION)

@tool
def generate_personalized_email(prospect: Dict[str, Any], trends: List[Dict[str, Any]], customer_type: str) -> Dict[str, Any]:
    """
    Generate personalized Thrads pitch email using Bedrock with structured response
    
    Args:
        prospect: Prospect information
        trends: Top trends for personalization
        customer_type: "publisher" or "advertiser"
        
    Returns:
        Dictionary with generated email content
    """
    if not prospect or not prospect.get('name'):
        raise ValueError("Prospect data with name is required")
    
    if customer_type not in ['publisher', 'advertiser']:
        raise ValueError(f"Invalid customer_type: {customer_type}")
    
    # Prepare email generation with tool calling
    trend_context = trends[:3] if trends else []
    
    # Use Bedrock Converse API with tool calling for structured response
    tool_config = {
        "tools": [
            {
                "toolSpec": {
                    "name": "create_email_copy",
                    "description": "Generate personalized email copy with subject line and body",
                    "inputSchema": {
                        "json": {
                            "type": "object",
                            "properties": {
                                "subject_line": {
                                    "type": "string",
                                    "description": "Email subject line with trend hook (max 60 characters)"
                                },
                                "email_body": {
                                    "type": "string",
                                    "description": "Email body content (minimum 200 words) with trend examples"
                                },
                                "call_to_action": {
                                    "type": "string",
                                    "description": "Clear call-to-action for the email"
                                }
                            },
                            "required": ["subject_line", "email_body", "call_to_action"]
                        }
                    }
                }
            }
        ]
    }
    
    # Create system message with email generation instructions
    system_message = f"""You are an expert email copywriter for Thrads.ai. Generate personalized email copy using the provided prospect and trend data.

PROSPECT:
- Name: {prospect.get('name')}
- Customer Type: {customer_type}
- Industry: {prospect.get('industry', 'Technology')}
- Location: {prospect.get('location', 'US')}
- Description: {prospect.get('description', '')}

TOP TRENDS:
{json.dumps(trend_context, indent=2)}

VALUE PROPOSITION:
- For Publishers: "Monetize trending content with targeted ads"
- For Advertisers: "Create trend-powered advertising campaigns"

REQUIREMENTS:
1. Subject line with trend hook (max 60 characters)
2. Email body (minimum 200 words) with specific trend examples
3. Clear call-to-action
4. Professional tone

You MUST use the create_email_copy tool to generate the structured email response."""
    
    messages = [{
        "role": "user",
        "content": [{"text": f"Generate personalized email copy for {prospect.get('name')} ({customer_type}) using the provided trends."}]
    }]
    
    try:
        response = bedrock_client.converse(
            modelId=ThradsConfig.BEDROCK_MODEL_ID,
            messages=messages,
            system=[{"text": system_message}],
            toolConfig=tool_config
        )
        
        output_message = response['output']['message']
        stop_reason = response['stopReason']
        
        if stop_reason == 'tool_use':
            # Extract tool use result
            for content in output_message['content']:
                if 'toolUse' in content:
                    tool_input = content['toolUse']['input']
                    
                    # Validate required fields
                    if not tool_input.get('subject_line'):
                        raise ValueError("Generated email missing subject_line")
                    
                    if not tool_input.get('email_body'):
                        raise ValueError("Generated email missing email_body")
                    
                    if len(tool_input.get('email_body', '')) < 100:
                        raise ValueError(f"Email body too short: {len(tool_input.get('email_body', ''))} characters")
                    
                    # Return structured response
                    return {
                        'status': 'success',
                        'email_copy': {
                            'subject_line': tool_input['subject_line'],
                            'email_body': tool_input['email_body'],
                            'call_to_action': tool_input['call_to_action'],
                            'metadata': {
                                'prospect_name': prospect.get('name'),
                                'customer_type': customer_type,
                                'trends_used': len(trend_context),
                                'generation_timestamp': datetime.now(timezone.utc).isoformat(),
                                'email_type': 'thrads_pitch'
                            }
                        }
                    }
        
        # Fallback if tool wasn't used
        raise RuntimeError("Model did not use the create_email_copy tool as expected")
        
    except Exception as e:
        raise RuntimeError(f"Failed to generate email with Bedrock: {e}")

# Create class wrapper for backward compatibility
class EmailGenerationTools:
    """Backward compatibility wrapper"""
    
    def __init__(self):
        pass
    
    @property
    def generate_personalized_email(self):
        return generate_personalized_email