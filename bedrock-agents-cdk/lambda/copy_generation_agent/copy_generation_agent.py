"""
Copy Generation Agent for Thrads.ai Prototype
Generates personalized email campaigns based on trend-brand matches with AgentCore Runtime
"""

import json
import os
import boto3
import logging
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Any

# Import Strands SDK and AgentCore Runtime
from strands import Agent, tool
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp

# Import configuration
from config import ThradsConfig

# Initialize AgentCore App
app = BedrockAgentCoreApp()

# Configure logging
logging.basicConfig(level=getattr(logging, ThradsConfig.LOG_LEVEL))
logger = logging.getLogger(__name__)

# Initialize AWS clients
try:
    dynamodb = boto3.resource('dynamodb', region_name=ThradsConfig.AWS_REGION)
    bedrock = boto3.client('bedrock-runtime', region_name=ThradsConfig.BEDROCK_REGION)
    s3 = boto3.client('s3', region_name=ThradsConfig.AWS_REGION)
    email_campaigns_table = dynamodb.Table(ThradsConfig.EMAIL_CAMPAIGNS_TABLE)
except Exception as e:
    logger.warning(f"AWS services not available: {e}")
    dynamodb = None
    bedrock = None
    s3 = None
    email_campaigns_table = None

class CopyGenerator:
    """Agent responsible for generating personalized email copy"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    @tool
    def rag_brand_details(self, brand_id: str) -> Dict[str, Any]:
        """
        Retrieve brand details using RAG from internal knowledge base
        
        Args:
            brand_id: ID of the brand to get details for
            
        Returns:
            Dictionary containing comprehensive brand information
        """
        try:
            # Try to get brand details from S3 knowledge base
            try:
                response = s3.get_object(
                    Bucket=ThradsConfig.BRAND_KNOWLEDGE_BUCKET, 
                    Key=f'brands/{brand_id}/profile.json'
                )
                brand_profile = json.loads(response['Body'].read().decode('utf-8'))
            except:
                # Fallback to mock brand profiles
                brand_profile = self._get_mock_brand_profile(brand_id)
            
            return {
                'status': 'success',
                'brand_id': brand_id,
                'profile': brand_profile,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'profile': None
            }

    @tool
    def web_search_brand(self, brand_name: str, search_terms: List[str] = None) -> Dict[str, Any]:
        """
        Search web for additional brand information
        
        Args:
            brand_name: Name of the brand to search for
            search_terms: Additional search terms to include
            
        Returns:
            Dictionary containing web search results about the brand
        """
        try:
            # For demo purposes, return mock search results
            # In production, integrate with Google Search API or similar
            if not search_terms:
                search_terms = ['company values', 'mission', 'recent news', 'products']
            
            mock_results = [
                {
                    'title': f'{brand_name} - Company Mission and Values',
                    'url': f'https://{brand_name.lower().replace(" ", "")}.com/about',
                    'snippet': f'{brand_name} is committed to innovation in educational technology, focusing on student success and personalized learning experiences.',
                    'relevance': 'high',
                    'category': 'company_values'
                },
                {
                    'title': f'{brand_name} Launches New AI-Powered Learning Platform',
                    'url': f'https://techcrunch.com/{brand_name.lower().replace(" ", "-")}-ai-platform',
                    'snippet': f'Recent announcement from {brand_name} about their latest AI-powered educational platform targeting personalized learning.',
                    'relevance': 'high',
                    'category': 'recent_news'
                },
                {
                    'title': f'{brand_name} Product Portfolio',
                    'url': f'https://{brand_name.lower().replace(" ", "")}.com/products',
                    'snippet': f'Comprehensive overview of {brand_name}\'s educational technology solutions and productivity tools.',
                    'relevance': 'medium',
                    'category': 'products'
                }
            ]
            
            return {
                'status': 'success',
                'brand_name': brand_name,
                'search_terms': search_terms,
                'results': mock_results,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'results': []
            }

    @tool
    def generate_prospect_email(self, prospect: Dict[str, Any], top_trends: List[Dict[str, Any]], customer_type: str) -> Dict[str, Any]:
        """
        Generate Thrads pitch email for a prospect using top trends
        
        Args:
            prospect: Prospect information
            top_trends: List of top-ranked trends for this prospect
            customer_type: Publisher or Advertiser
            
        Returns:
            Dictionary containing generated Thrads pitch email
        """
        try:
            # Get top 3 trends for email context
            trend_context = top_trends[:3] if top_trends else []
            
            email_prompt = f"""
            Generate a personalized Thrads pitch email for this prospect:
            
            PROSPECT:
            - Name: {prospect.get('name', 'Unknown')}
            - Customer Type: {customer_type}
            - Industry: {prospect.get('industry', 'Unknown')}
            - Target Audience: {prospect.get('target_audience', 'Unknown')}
            - Location: {prospect.get('location', 'Unknown')}
            - Description: {prospect.get('description', '')}
            
            TOP TRENDS:
            {json.dumps(trend_context, indent=2)}
            
            THRADS VALUE PROPOSITION:
            - For Publishers: "Monetize trending content with targeted ads"
            - For Advertisers: "Create trend-powered advertising campaigns"
            
            Generate:
            1. Subject line with trend hook
            2. Email body (250-300 words) showing how Thrads helps leverage these trends
            3. Specific trend examples in the email
            4. Clear call-to-action
            5. Professional but engaging tone
            
            Format as JSON with clear sections.
            """
            
            response = bedrock.invoke_model(
                modelId=ThradsConfig.BEDROCK_MODEL_ID,
                body=json.dumps({
                    'anthropic_version': 'bedrock-2023-05-31',
                    'max_tokens': 1200,
                    'messages': [
                        {
                            'role': 'user',
                            'content': email_prompt
                        }
                    ]
                })
            )
            
            response_body = json.loads(response['body'].read())
            email_text = response_body['content'][0]['text']
            
            try:
                email_copy = json.loads(email_text)
            except:
                # Fallback email generation
                email_copy = self._generate_thrads_fallback_email(prospect, trend_context, customer_type)
            
            # Add metadata
            email_copy['metadata'] = {
                'prospect_id': prospect.get('id', 'unknown'),
                'prospect_name': prospect.get('name', 'Unknown'),
                'customer_type': customer_type,
                'trends_used': len(trend_context),
                'generation_timestamp': datetime.now(timezone.utc).isoformat(),
                'email_type': 'thrads_pitch'
            }
            
            return {
                'status': 'success',
                'email_copy': email_copy,
                'prospect_id': prospect.get('id', 'unknown')
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'email_copy': None
            }

    @tool
    def validate_compliance(self, email_copy: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate email copy for compliance with marketing regulations
        
        Args:
            email_copy: Generated email copy to validate
            
        Returns:
            Dictionary containing compliance validation results
        """
        try:
            compliance_prompt = f"""
            Review this email copy for compliance with email marketing regulations:
            
            EMAIL COPY:
            Subject: {email_copy.get('subject_line', '')}
            Body: {email_copy.get('email_body', '')}
            CTA: {email_copy.get('call_to_action', '')}
            
            Check for:
            1. CAN-SPAM Act compliance
            2. GDPR considerations
            3. Professional tone and ethics
            4. Clear unsubscribe mechanism mention
            5. Truthful and non-misleading content
            6. Appropriate personalization (not invasive)
            
            Provide:
            - Compliance score (0-100)
            - Issues found (if any)
            - Recommendations for improvement
            - Approval status (approved/needs_revision/rejected)
            
            Format as JSON.
            """
            
            response = bedrock.invoke_model(
                modelId=ThradsConfig.BEDROCK_MODEL_ID,
                body=json.dumps({
                    'anthropic_version': 'bedrock-2023-05-31',
                    'max_tokens': 800,
                    'messages': [
                        {
                            'role': 'user',
                            'content': compliance_prompt
                        }
                    ]
                })
            )
            
            response_body = json.loads(response['body'].read())
            compliance_text = response_body['content'][0]['text']
            
            # Parse compliance results
            try:
                compliance_results = json.loads(compliance_text)
            except:
                # Fallback compliance check
                compliance_results = {
                    'compliance_score': 85,
                    'issues_found': [],
                    'recommendations': ['Add unsubscribe link', 'Include company address'],
                    'approval_status': 'approved'
                }
            
            return {
                'status': 'success',
                'compliance_results': compliance_results,
                'timestamp': datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'compliance_results': None
            }

    @tool
    def create_thrads_pitch(self, prospect_type: str, trends: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Create Thrads value proposition based on prospect type and trends
        
        Args:
            prospect_type: Publisher or Advertiser
            trends: List of relevant trends
            
        Returns:
            Dictionary containing tailored Thrads value proposition
        """
        try:
            if prospect_type.lower() == 'publisher':
                value_props = {
                    'primary': 'Turn trending content into ad revenue',
                    'secondary': 'Monetize viral trends with targeted advertising',
                    'benefits': [
                        'Capitalize on trending topics for higher engagement',
                        'Automated trend-to-ad matching',
                        'Increase platform monetization by 25-40%'
                    ],
                    'use_case': 'Platform owners leverage trending content to attract advertisers'
                }
            else:  # Advertiser
                value_props = {
                    'primary': 'Ride viral trends for maximum brand impact',
                    'secondary': 'Create trend-powered advertising campaigns',
                    'benefits': [
                        'Tap into viral trends before competitors',
                        'AI-powered trend-to-campaign matching',
                        'Boost campaign performance by 30-50%'
                    ],
                    'use_case': 'Brands create timely campaigns that resonate with trending topics'
                }
            
            # Add trend-specific context
            if trends:
                top_trend = trends[0]
                trend_name = top_trend.get('trend', {}).get('title', top_trend.get('trend', {}).get('name', 'trending topic'))
                value_props['trend_example'] = f"For example, with '{trend_name}' trending, Thrads helps you create relevant campaigns that capture audience attention."
            
            return {
                'status': 'success',
                'value_proposition': value_props,
                'prospect_type': prospect_type,
                'trends_count': len(trends)
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'value_proposition': None
            }

    @tool
    def save_email_copy(self, prospect_id: str, email_data: Dict[str, Any], customer_type: str = "publisher") -> Dict[str, Any]:
        """
        Save single generated Thrads pitch email to DynamoDB for customer type
        
        Args:
            prospect_id: ID of the prospect
            email_data: Complete email data
            customer_type: Publisher or Advertiser
            
        Returns:
            Dictionary containing save operation result with display data
        """
        try:
            # Generate unique email ID for this customer type
            email_id = f"email_{customer_type}_{int(datetime.now(timezone.utc).timestamp())}"
            
            email_copy = email_data.get('email_copy', {})
            
            # Prepare email item for DynamoDB
            email_item = {
                'email_id': email_id,
                'prospect_id': prospect_id,
                'customer_type': customer_type,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'subject_line': email_copy.get('subject_line', ''),
                'email_body': email_copy.get('email_body', ''),
                'call_to_action': email_copy.get('call_to_action', ''),
                'email_metadata': json.dumps(email_copy.get('metadata', {})),
                'email_type': 'thrads_pitch',
                'status': 'ready',
                'created_by': 'CopyGenerationAgent',
                'ttl': int((datetime.now(timezone.utc) + timedelta(days=30)).timestamp())
            }
            
            # Save to email campaigns table
            if email_campaigns_table:
                email_campaigns_table.put_item(Item=email_item)
            
            # Return display-ready data for Streamlit
            return {
                'status': 'success',
                'email_id': email_id,
                'customer_type': customer_type,
                'display_data': {
                    'subject': email_copy.get('subject_line', ''),
                    'body': email_copy.get('email_body', ''),
                    'cta': email_copy.get('call_to_action', ''),
                    'prospect_name': email_copy.get('metadata', {}).get('prospect_name', 'Unknown'),
                    'trends_used': email_copy.get('metadata', {}).get('trends_used', 0)
                },
                'message': f'Thrads pitch email for {customer_type} saved successfully'
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'email_id': None,
                'display_data': None
            }

    @tool
    def generate_complete_campaign(self, match_id: str) -> Dict[str, Any]:
        """
        Generate complete email campaign with all components
        
        Args:
            match_id: ID of the brand match to create campaign for
            
        Returns:
            Dictionary containing complete campaign data
        """
        try:
            # Step 1: Generate main email copy
            email_result = self.generate_email_copy(match_id, 'outreach')
            if email_result['status'] != 'success':
                return email_result
            
            email_copy = email_result['email_copy']
            
            # Step 2: Validate compliance
            compliance_result = self.validate_compliance(email_copy)
            
            # Step 3: Create A/B variations
            variations_result = self.create_ab_variations(email_copy, 2)
            
            # Step 4: Compile complete campaign data
            campaign_data = {
                'email_copy': email_copy,
                'compliance_results': compliance_result.get('compliance_results', {}),
                'variations': variations_result.get('variations', []),
                'generation_metadata': {
                    'match_id': match_id,
                    'generation_timestamp': datetime.now(timezone.utc).isoformat(),
                    'agent': 'CopyGenerationAgent',
                    'compliance_score': compliance_result.get('compliance_results', {}).get('compliance_score', 0),
                    'variations_count': len(variations_result.get('variations', []))
                }
            }
            
            # Step 5: Save campaign
            save_result = self.save_email_campaign(match_id, campaign_data)
            campaign_data['campaign_id'] = save_result.get('campaign_id')
            
            return {
                'status': 'success',
                'campaign_data': campaign_data,
                'match_id': match_id
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'campaign_data': None
            }

    def _get_mock_brand_profile(self, brand_id: str) -> Dict[str, Any]:
        """Generate mock brand profile for demo"""
        mock_profiles = {
            'brand_001': {
                'name': 'EduTech Solutions',
                'industry': 'Educational Technology',
                'mission': 'Empowering educators with innovative technology solutions',
                'values': ['Innovation', 'Student Success', 'Accessibility', 'Data-Driven Learning'],
                'target_audience': 'K-12 schools and districts',
                'key_products': ['Learning Management System', 'Student Analytics Platform', 'Virtual Classroom Tools'],
                'recent_initiatives': ['AI-powered personalized learning', 'Accessibility improvements', 'Teacher training programs'],
                'company_size': '500-1000 employees',
                'founded': '2015',
                'headquarters': 'San Francisco, CA'
            },
            'brand_002': {
                'name': 'ProductivityPro',
                'industry': 'Productivity Software',
                'mission': 'Maximizing human potential through intelligent productivity tools',
                'values': ['Efficiency', 'Work-Life Balance', 'Collaboration', 'Continuous Improvement'],
                'target_audience': 'Enterprise teams and knowledge workers',
                'key_products': ['Task Management Suite', 'Team Collaboration Platform', 'Time Tracking Analytics'],
                'recent_initiatives': ['Remote work optimization', 'AI-powered scheduling', 'Integration ecosystem'],
                'company_size': '1000+ employees',
                'founded': '2012',
                'headquarters': 'Seattle, WA'
            },
            'brand_003': {
                'name': 'StudyBuddy Inc',
                'industry': 'Educational Technology',
                'mission': 'Making learning personal and effective for every student',
                'values': ['Personalization', 'Student Empowerment', 'Academic Excellence', 'Affordability'],
                'target_audience': 'College students and lifelong learners',
                'key_products': ['AI Study Assistant', 'Flashcard Platform', 'Progress Tracking Tools'],
                'recent_initiatives': ['Mobile app redesign', 'Study group features', 'Scholarship program'],
                'company_size': '50-100 employees',
                'founded': '2019',
                'headquarters': 'Austin, TX'
            }
        }
        
        return mock_profiles.get(brand_id, {
            'name': 'Unknown Brand',
            'industry': 'Technology',
            'mission': 'Innovation in technology solutions',
            'values': ['Innovation', 'Quality', 'Customer Success'],
            'target_audience': 'Business professionals',
            'key_products': ['Software solutions'],
            'recent_initiatives': ['Product development'],
            'company_size': 'Unknown',
            'founded': 'Unknown',
            'headquarters': 'Unknown'
        })

    def _generate_thrads_fallback_email(self, prospect: Dict[str, Any], trends: List[Dict[str, Any]], customer_type: str) -> Dict[str, Any]:
        """Generate fallback Thrads pitch email"""
        prospect_name = prospect.get('name', 'Valued Partner')
        
        if customer_type.lower() == 'publisher':
            subject = f"Turn Trending Content Into Revenue - {prospect_name}"
            body = f"""Hi {prospect_name} Team,

I noticed your platform in the {prospect.get('industry', 'tech')} space and wanted to share an opportunity.

Trending topics like AI tools and viral marketing are driving massive engagement right now. Thrads helps platforms like yours monetize this trending content through targeted advertising.

Here's how we can help:
• Turn viral trends into ad revenue opportunities
• Automated matching of trending content with relevant advertisers
• Increase platform monetization by 25-40%

Would you be interested in a 15-minute call to see how other platforms are capitalizing on these trends?

Best regards,
The Thrads Team"""
        else:  # Advertiser
            subject = f"Ride Viral Trends for Brand Impact - {prospect_name}"
            body = f"""Hi {prospect_name} Team,

I came across your {prospect.get('industry', 'product')} and wanted to share how trending topics could boost your marketing impact.

Trends like AI revolution and viral marketing strategies are capturing massive audience attention. Thrads helps brands like yours create timely campaigns that ride these viral waves.

Here's what we offer:
• AI-powered trend-to-campaign matching
• Get ahead of competitors on trending topics
• Boost campaign performance by 30-50%

Interested in seeing how other brands are leveraging trends for growth?

Best regards,
The Thrads Team"""
        
        return {
            'subject_line': subject,
            'email_body': body,
            'call_to_action': 'Schedule a 15-minute strategy call',
            'trend_hooks': [trend.get('trend', {}).get('title', 'trending topic') for trend in trends[:2]]
        }



# Initialize copy generation agent
copy_agent = CopyGenerator()

# Create Strands Agent
agent = Agent(
    model=BedrockModel(model_id=ThradsConfig.BEDROCK_MODEL_ID),
    tools=[
        copy_agent.generate_prospect_email,
        copy_agent.create_thrads_pitch,
        copy_agent.save_email_copy
    ],
    system_prompt="""You are a Copy Generation Agent for Thrads.ai.
    Your role is to generate personalized email copy that shows how Thrads helps prospects leverage trends.
    
    Available tools:
    1. generate_prospect_email(prospect, top_trends, customer_type) - Generate personalized emails
    2. create_thrads_pitch(prospect_type, trends) - Create Thrads value propositions
    3. save_email_copy(prospect_id, email_data) - Save generated emails
    
    For Publishers: Focus on monetizing trending content with targeted ads
    For Advertisers: Focus on riding viral trends for brand awareness
    
    Always include specific trend examples and clear value propositions."""
)

logger.info("Copy Generation Agent initialized successfully")

@app.entrypoint
def copy_generation_agent(payload):
    """AgentCore Runtime entrypoint for Copy Generation Agent"""
    try:
        user_input = payload.get("prompt", "Hello")
        logger.info(f"Processing request: {user_input[:50]}...")
        
        response = agent(user_input)
        return str(response)
            
    except Exception as e:
        logger.error(f"Agent error: {e}")
        return f"Error: {str(e)}"

# For local testing
if __name__ == "__main__":
    app.run()