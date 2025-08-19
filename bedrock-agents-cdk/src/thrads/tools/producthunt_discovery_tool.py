"""
ProductHunt Prospect Discovery Tool
Singular purpose: Discover prospects from ProductHunt API
"""

import requests
import logging
from datetime import datetime, timezone
from typing import Dict, List, Any
from strands import tool
from config import ThradsConfig

logger = logging.getLogger(__name__)

@tool
def discover_producthunt_prospects(customer_type: str, category: str, collection_filter: str = "Featured Today", max_prospects: int = 2) -> Dict[str, Any]:
    """
    Discover prospects from ProductHunt API with category and collection filtering
    
    Args:
        customer_type: "publisher" or "advertiser"
        category: Specific subcategory (e.g., "AI Tools & APIs")
        collection_filter: ProductHunt collection (e.g., "Featured Today", "Trending This Week")
        max_prospects: Maximum prospects to return
        
    Returns:
        Dictionary with discovered prospects
    """
    if customer_type not in ['publisher', 'advertiser']:
        raise ValueError(f"Invalid customer_type: {customer_type}")
    
    if max_prospects < 1 or max_prospects > 10:
        raise ValueError(f"Invalid max_prospects: {max_prospects}")
    
    api_key = ThradsConfig.get_api_key('producthunt')
    if not api_key:
        raise RuntimeError("ProductHunt API key not configured")
    
    # Build query with higher limit to account for empty names
    query = '''
    {
      posts(first: 50) {
        edges {
          node {
            id
            name
            tagline
            description
            votesCount
            website
            createdAt
            topics {
              edges {
                node {
                  name
                }
              }
            }
          }
        }
      }
    }
    '''
    
    headers = {
        'Authorization': f'Bearer {api_key}',
        'Content-Type': 'application/json'
    }
    
    try:
        response = requests.post(
            'https://api.producthunt.com/v2/api/graphql',
            json={'query': query},
            headers=headers,
            timeout=15
        )
        
        if response.status_code == 401:
            return {
                'status': 'error',
                'error_code': 'UNAUTHORIZED',
                'message': 'ProductHunt API token is invalid or expired. Check PRODUCTHUNT_TOKEN configuration.',
                'prospects': []
            }
        elif response.status_code == 403:
            return {
                'status': 'error',
                'error_code': 'FORBIDDEN', 
                'message': 'ProductHunt API access denied. Token may not have required permissions.',
                'prospects': []
            }
        elif response.status_code == 429:
            return {
                'status': 'error',
                'error_code': 'RATE_LIMITED',
                'message': 'ProductHunt API rate limit exceeded. Wait before retrying.',
                'prospects': []
            }
        elif response.status_code != 200:
            return {
                'status': 'error',
                'error_code': f'HTTP_{response.status_code}',
                'message': f'ProductHunt API error: {response.text}',
                'prospects': []
            }
        
        response_data = response.json()
        if 'data' not in response_data:
            return {
                'status': 'error',
                'error_code': 'INVALID_RESPONSE',
                'message': 'ProductHunt API returned invalid response format',
                'prospects': []
            }
            
    except requests.exceptions.Timeout:
        return {
            'status': 'error',
            'error_code': 'TIMEOUT',
            'message': 'ProductHunt API request timed out after 15 seconds',
            'prospects': []
        }
    except requests.exceptions.ConnectionError:
        return {
            'status': 'error',
            'error_code': 'CONNECTION_ERROR',
            'message': 'Cannot connect to ProductHunt API. Check internet connection.',
            'prospects': []
        }
    except Exception as e:
        return {
            'status': 'error',
            'error_code': 'UNKNOWN_ERROR',
            'message': f'ProductHunt API unexpected error: {str(e)}',
            'prospects': []
        }
    
    prospects = []
    for edge in response_data['data']['posts']['edges']:
        node = edge['node']
        
        # Filter by category and customer type
        if _matches_category(node, category) and _matches_customer_type(node, customer_type):
            # Ensure name is not empty
            name = _sanitize_string(node.get('name', ''))
            if not name:
                name = f"Product_{node.get('id', 'Unknown')}"
            
            prospects.append({
                'id': f"{customer_type[:3]}_{node['id']}",
                'name': name,
                'tagline': _sanitize_string(node.get('tagline', '')),
                'description': _sanitize_string(node.get('description', '')),
                'category': category,
                'customer_type': customer_type,
                'industry': _classify_industry(node),
                'location': 'US',
                'website': node.get('website', ''),
                'votes': int(node.get('votesCount', 0)),
                'created_at': node.get('createdAt', ''),
                'discovery_timestamp': datetime.now(timezone.utc).isoformat(),
                'collection_filter': collection_filter
            })
    
    return {
        'status': 'success',
        'prospects': prospects[:max_prospects],
        'total_count': len(prospects[:max_prospects]),
        'customer_type': customer_type,
        'category': category
    }

def _matches_customer_type(product_node: Dict[str, Any], customer_type: str) -> bool:
    """Check if product matches customer type"""
    text = f"{product_node.get('name', '')} {product_node.get('tagline', '')}".lower()
    
    if customer_type == 'publisher':
        keywords = ['platform', 'api', 'saas', 'service', 'tool', 'dashboard']
    else:  # advertiser
        keywords = ['app', 'consumer', 'brand', 'product', 'marketplace']
    
    return any(keyword in text for keyword in keywords)

def _classify_industry(product_node: Dict[str, Any]) -> str:
    """Classify product industry"""
    text = f"{product_node.get('name', '')} {product_node.get('tagline', '')}".lower()
    
    if any(word in text for word in ['ai', 'artificial']):
        return 'AI & Machine Learning'
    elif any(word in text for word in ['developer', 'api']):
        return 'Developer Tools'
    elif any(word in text for word in ['marketing', 'social']):
        return 'Marketing & Advertising'
    else:
        return 'Technology'

def _get_order_param(collection_filter: str) -> str:
    """Get ProductHunt API order parameter from collection filter"""
    filter_map = {
        "Featured Today": "FEATURED",
        "Trending This Week": "POPULAR", 
        "Recently Launched": "NEWEST",
        "Top Rated": "POPULAR",
        "Most Popular": "POPULAR"
    }
    return filter_map.get(collection_filter, "FEATURED")

def _matches_category(product_node: Dict[str, Any], category: str) -> bool:
    """Check if product matches specific category using topics and content"""
    text = f"{product_node.get('name', '')} {product_node.get('tagline', '')} {product_node.get('description', '')}".lower()
    
    # Get ProductHunt topics
    topics = []
    if 'topics' in product_node and 'edges' in product_node['topics']:
        topics = [topic['node']['name'].lower() for topic in product_node['topics']['edges']]
    
    # Category keyword mapping with broader terms
    category_keywords = {
        "AI Tools & APIs": ["ai", "artificial", "intelligence", "machine learning", "ml", "api", "llm", "gpt", "neural"],
        "Machine Learning Platforms": ["machine learning", "ml", "data science", "analytics", "tensor", "model"],
        "Code Editors & IDEs": ["code", "editor", "ide", "development", "programming", "developer"],
        "API Management": ["api", "integration", "webhook", "rest", "graphql", "endpoint"],
        "Project Management": ["project", "task", "team", "collaboration", "workflow", "productivity"],
        "CRM & Sales Tools": ["crm", "sales", "customer", "lead", "pipeline", "relationship"],
        "Cloud Services": ["cloud", "aws", "azure", "hosting", "infrastructure", "server", "deployment"],
        "Software Companies": ["software", "saas", "platform", "application", "app", "tool"],
        "E-commerce Retailers": ["ecommerce", "shop", "store", "retail", "marketplace", "commerce"],
        "Fashion & Lifestyle": ["fashion", "lifestyle", "clothing", "style", "beauty", "design"]
    }
    
    keywords = category_keywords.get(category, category.lower().split())
    
    # Check in text content
    text_match = any(keyword in text for keyword in keywords)
    
    # Check in ProductHunt topics
    topic_match = any(keyword in topic for topic in topics for keyword in keywords)
    
    return text_match or topic_match

def _sanitize_string(text: str) -> str:
    """Sanitize string input"""
    if not text or not isinstance(text, str):
        return ''
    import re
    return re.sub(r'[<>"\'\/\\]', '', text.strip())[:500]