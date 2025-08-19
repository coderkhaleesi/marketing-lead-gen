#!/usr/bin/env python3
"""
Content Analyzer Tool
Extract and summarize content from URLs for better trend analysis
"""

import requests
from bs4 import BeautifulSoup
import logging
import json
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import ThradsConfig

logger = logging.getLogger(__name__)

@tool
def analyze_url_content(url: str, trend_title: str = "") -> Dict[str, Any]:
    """
    Extract and analyze content from URL to create rich trend summary
    
    Args:
        url: URL to analyze
        trend_title: Title of the trend for context
        
    Returns:
        Dictionary with extracted content and AI summary
    """
    if not url:
        return {"status": "error", "error": "URL is required"}
    
    try:
        # Extract content from URL
        content_data = _extract_url_content(url)
        
        if content_data["status"] == "error":
            return content_data
        
        # Generate AI summary using Bedrock
        summary = _generate_ai_summary(content_data["content"], trend_title, url)
        
        return {
            "status": "success",
            "url": url,
            "title": content_data.get("title", trend_title),
            "content_length": len(content_data.get("content", "")),
            "extracted_text": content_data.get("content", "")[:500],  # First 500 chars
            "ai_summary": summary,
            "key_points": _extract_key_points(content_data.get("content", "")),
            "analyzed_at": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logger.error(f"Content analysis failed for {url}: {e}")
        return {
            "status": "error", 
            "error": str(e),
            "url": url
        }

def _extract_url_content(url: str) -> Dict[str, Any]:
    """Extract text content from URL with retry mechanism"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    # Try with different timeout values
    timeouts = [8, 12, 20]
    
    for attempt, timeout in enumerate(timeouts, 1):
        try:
            logger.info(f"Fetching content from {url} (attempt {attempt}, timeout {timeout}s)")
            response = requests.get(url, headers=headers, timeout=timeout, allow_redirects=True)
            logger.info(f"Response status for {url}: {response.status_code}")
            response.raise_for_status()
            break  # Success, exit retry loop
            
        except requests.exceptions.Timeout:
            if attempt < len(timeouts):
                logger.warning(f"Timeout on attempt {attempt} for {url}, retrying...")
                continue
            else:
                raise  # Final attempt failed
        except requests.exceptions.RequestException:
            raise  # Don't retry on other request errors
    
    try:
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Extract title
        title = soup.find('title')
        title_text = title.get_text().strip() if title else ""
        
        # Extract main content
        content_selectors = [
            'article', 'main', '.content', '.post-content', 
            '.entry-content', '.article-body', 'p'
        ]
        
        content_text = ""
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                content_text = ' '.join([elem.get_text().strip() for elem in elements])
                break
        
        if not content_text:
            content_text = soup.get_text()
        
        # Clean up text
        content_text = ' '.join(content_text.split())[:2000]  # Limit to 2000 chars
        
        return {
            "status": "success",
            "title": title_text,
            "content": content_text
        }
        
    except requests.exceptions.Timeout:
        logger.warning(f"URL request timed out for {url}")
        return {"status": "error", "error": "URL request timed out"}
    except requests.exceptions.ConnectionError as e:
        logger.warning(f"Connection error for {url}: {e}")
        return {"status": "error", "error": f"Connection failed: {str(e)}"}
    except requests.exceptions.HTTPError as e:
        logger.warning(f"HTTP error for {url}: {e} (Status: {e.response.status_code if e.response else 'Unknown'})")
        return {"status": "error", "error": f"HTTP {e.response.status_code if e.response else 'error'}: {str(e)}"}
    except requests.exceptions.RequestException as e:
        logger.warning(f"Request exception for {url}: {e}")
        return {"status": "error", "error": f"Request failed: {str(e)}"}
    except Exception as e:
        logger.error(f"Unexpected error extracting content from {url}: {e}")
        return {"status": "error", "error": f"Content extraction failed: {str(e)}"}

def _generate_ai_summary(content: str, title: str, url: str) -> str:
    """Generate AI summary of content using Bedrock"""
    try:
        import boto3
        
        # Use proper AWS session with profile
        session = boto3.Session(profile_name=ThradsConfig.AWS_PROFILE)
        bedrock = session.client('bedrock-runtime', region_name=ThradsConfig.AWS_REGION)
        
        prompt = f"""Analyze this trending content and create a concise summary for marketing purposes:

TITLE: {title}
URL: {url}
CONTENT: {content[:1500]}

Create a 2-3 sentence summary that captures:
1. The main trend or topic
2. Why it's relevant for marketing/advertising
3. Key insights or opportunities

Summary:"""
        
        request_body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 200,
            "temperature": 0.3,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        response = bedrock.invoke_model(
            modelId=ThradsConfig.BEDROCK_MODEL_ID,
            body=json.dumps(request_body)
        )
        
        response_body = json.loads(response['body'].read())
        return response_body['content'][0]['text'].strip()
        
    except Exception as e:
        logger.error(f"AI summary generation failed: {e}")
        # Fallback to simple summary
        return _create_simple_summary(content, title)

def _create_simple_summary(content: str, title: str) -> str:
    """Create simple summary without AI"""
    sentences = content.split('.')[:3]  # First 3 sentences
    summary = '. '.join([s.strip() for s in sentences if len(s.strip()) > 20])
    return summary[:300] + "..." if len(summary) > 300 else summary

def _extract_key_points(content: str) -> list:
    """Extract key points from content"""
    key_points = []
    
    # Look for numbered lists, bullet points, or key phrases
    lines = content.split('\n')
    for line in lines:
        line = line.strip()
        if any(line.startswith(prefix) for prefix in ['•', '-', '*', '1.', '2.', '3.']):
            key_points.append(line[:100])
        elif any(keyword in line.lower() for keyword in ['key', 'important', 'trend', 'strategy']):
            key_points.append(line[:100])
    
    return key_points[:5]  # Top 5 key points