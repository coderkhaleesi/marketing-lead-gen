"""
Mock data methods for Trend Acquisition Agent
Production-ready fallback data for demo purposes
"""

from typing import Dict, List, Any
from datetime import datetime

def get_mock_producthunt_data(customer_type: str, category: str) -> Dict[str, Any]:
    """Generate mock ProductHunt data"""
    if customer_type == "publisher":
        return {
            'data': {
                'posts': {
                    'edges': [
                        {
                            'node': {
                                'id': 'pub_001',
                                'name': 'Snowglobe',
                                'tagline': 'Simulate real users to test your AI before launch',
                                'description': 'AI testing platform that simulates real user interactions',
                                'votesCount': 245,
                                'website': 'https://snowglobe.ai',
                                'createdAt': datetime.utcnow().isoformat()
                            }
                        },
                        {
                            'node': {
                                'id': 'pub_002', 
                                'name': 'Macaron AI',
                                'tagline': 'The AI that instantly gets you and cooks up mini-apps',
                                'description': 'AI-powered mini-app generator for rapid prototyping',
                                'votesCount': 189,
                                'website': 'https://macaron.ai',
                                'createdAt': datetime.utcnow().isoformat()
                            }
                        }
                    ]
                }
            }
        }
    else:  # advertiser
        return {
            'data': {
                'posts': {
                    'edges': [
                        {
                            'node': {
                                'id': 'adv_001',
                                'name': 'Anything',
                                'tagline': 'Agent that ships mobile apps & web. Everything built in',
                                'description': 'AI agent that builds complete mobile and web applications',
                                'votesCount': 312,
                                'website': 'https://anything.world',
                                'createdAt': datetime.utcnow().isoformat()
                            }
                        },
                        {
                            'node': {
                                'id': 'adv_002',
                                'name': 'Macaron AI',
                                'tagline': 'The AI that instantly gets you and cooks up mini-apps',
                                'description': 'AI-powered mini-app generator for rapid prototyping',
                                'votesCount': 278,
                                'website': 'https://macaron.ai',
                                'createdAt': datetime.utcnow().isoformat()
                            }
                        }
                    ]
                }
            }
        }

def get_mock_youtube_data(category: str, region: str) -> Dict[str, Any]:
    """Generate mock YouTube trending data"""
    return {
        'items': [
            {
                'id': 'yt_001',
                'snippet': {
                    'title': 'AI Tools That Will Change Everything in 2024',
                    'channelTitle': 'TechTrends',
                    'publishedAt': datetime.utcnow().isoformat(),
                    'description': 'Comprehensive overview of AI tools transforming industries',
                    'tags': ['AI', 'technology', 'productivity', 'automation']
                },
                'statistics': {
                    'viewCount': '1250000',
                    'likeCount': '45000',
                    'commentCount': '3200'
                }
            },
            {
                'id': 'yt_002',
                'snippet': {
                    'title': 'Viral Marketing Strategies That Actually Work',
                    'channelTitle': 'MarketingPro',
                    'publishedAt': datetime.utcnow().isoformat(),
                    'description': 'Proven viral marketing strategies for modern brands',
                    'tags': ['marketing', 'viral', 'social media', 'branding']
                },
                'statistics': {
                    'viewCount': '890000',
                    'likeCount': '32000',
                    'commentCount': '2100'
                }
            }
        ]
    }