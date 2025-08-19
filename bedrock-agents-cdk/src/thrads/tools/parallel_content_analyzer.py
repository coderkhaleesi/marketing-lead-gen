#!/usr/bin/env python3
"""
Parallel Content Analyzer Tool
Concurrent URL analysis with throttling and rate limiting
"""

import asyncio
import aiohttp
import logging
from datetime import datetime, timezone
from typing import Dict, Any, List
from strands import tool
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))
from config import ThradsConfig

logger = logging.getLogger(__name__)

@tool
async def analyze_urls_parallel(urls: List[str], max_concurrent: int = 3) -> Dict[str, Any]:
    """
    Analyze multiple URLs in parallel with throttling
    
    Args:
        urls: List of URLs to analyze
        max_concurrent: Maximum concurrent requests (default: 3)
        
    Returns:
        Dictionary with analysis results for all URLs
    """
    if not urls:
        return {"status": "error", "error": "No URLs provided"}
    
    # Limit concurrent requests to avoid rate limiting
    semaphore = asyncio.Semaphore(max_concurrent)
    
    async def analyze_single_url(session: aiohttp.ClientSession, url: str) -> Dict[str, Any]:
        """Analyze single URL with rate limiting"""
        async with semaphore:
            try:
                # Add delay between requests
                await asyncio.sleep(0.5)
                
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        content = await response.text()
                        
                        # Extract key information
                        title = _extract_title(content)
                        summary = _create_summary(content[:2000])  # First 2000 chars
                        
                        return {
                            "url": url,
                            "status": "success",
                            "title": title,
                            "content_length": len(content),
                            "summary": summary,
                            "analyzed_at": datetime.now(timezone.utc).isoformat()
                        }
                    else:
                        return {
                            "url": url,
                            "status": "error",
                            "error": f"HTTP {response.status}"
                        }
                        
            except asyncio.TimeoutError:
                return {"url": url, "status": "error", "error": "Timeout"}
            except Exception as e:
                return {"url": url, "status": "error", "error": str(e)}
    
    # Execute parallel analysis
    try:
        connector = aiohttp.TCPConnector(limit=max_concurrent)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [analyze_single_url(session, url) for url in urls[:10]]  # Limit to 10 URLs
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            successful_analyses = []
            failed_analyses = []
            
            for result in results:
                if isinstance(result, Exception):
                    failed_analyses.append({"error": str(result)})
                elif result.get("status") == "success":
                    successful_analyses.append(result)
                else:
                    failed_analyses.append(result)
            
            return {
                "status": "completed",
                "total_urls": len(urls),
                "successful_analyses": len(successful_analyses),
                "failed_analyses": len(failed_analyses),
                "results": successful_analyses,
                "failures": failed_analyses,
                "max_concurrent": max_concurrent,
                "analyzed_at": datetime.now(timezone.utc).isoformat()
            }
            
    except Exception as e:
        logger.error(f"Parallel analysis failed: {e}")
        return {
            "status": "error",
            "error": str(e),
            "total_urls": len(urls)
        }

def _extract_title(html_content: str) -> str:
    """Extract title from HTML content"""
    try:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html_content, 'html.parser')
        title_tag = soup.find('title')
        return title_tag.get_text().strip() if title_tag else "No title found"
    except:
        # Fallback without BeautifulSoup
        import re
        title_match = re.search(r'<title[^>]*>([^<]+)</title>', html_content, re.IGNORECASE)
        return title_match.group(1).strip() if title_match else "No title found"

def _create_summary(content: str) -> str:
    """Create simple summary from content"""
    # Remove HTML tags
    import re
    clean_content = re.sub(r'<[^>]+>', ' ', content)
    
    # Get first few sentences
    sentences = clean_content.split('.')[:3]
    summary = '. '.join([s.strip() for s in sentences if len(s.strip()) > 20])
    
    return summary[:300] + "..." if len(summary) > 300 else summary

@tool
def batch_content_analysis(search_results: List[Dict[str, Any]], batch_size: int = 5) -> Dict[str, Any]:
    """
    Synchronous wrapper for parallel content analysis
    
    Args:
        search_results: List of search results with URLs
        batch_size: Number of URLs to process in parallel
        
    Returns:
        Dictionary with batch analysis results
    """
    # Extract URLs from search results
    urls = []
    for result in search_results:
        if isinstance(result, dict) and 'url' in result:
            urls.append(result['url'])
        elif isinstance(result, dict) and 'href' in result:
            urls.append(result['href'])
    
    if not urls:
        return {"status": "error", "error": "No URLs found in search results"}
    
    # Run async analysis in sync context
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(analyze_urls_parallel(urls, batch_size))
        loop.close()
        return result
    except Exception as e:
        return {"status": "error", "error": str(e)}