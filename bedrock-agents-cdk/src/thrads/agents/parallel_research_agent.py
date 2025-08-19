#!/usr/bin/env python3
"""
Parallel Research Agent
Specialized agent for concurrent content analysis and research
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from strands import Agent
from config import ThradsConfig
from src.thrads.tools.parallel_content_analyzer import analyze_urls_parallel, batch_content_analysis
# from src.thrads.tools.internet_search_tool import internet_search  # Import when needed

def create_parallel_research_agent() -> Agent:
    """Create parallel research agent for concurrent analysis"""
    
    return Agent(
        name="parallel_research_agent",
        model=ThradsConfig.BEDROCK_MODEL_ID,
        tools=[
            batch_content_analysis,
            analyze_urls_parallel
        ],
        system_prompt="""You are a Parallel Research Agent specializing in concurrent content analysis and research.

MISSION: Efficiently analyze multiple sources simultaneously using parallel processing capabilities.

CORE CAPABILITIES:
- Internet search for multiple topics
- Parallel URL content analysis (up to 10 URLs concurrently)
- Batch processing with intelligent throttling
- Rate limiting and error handling
- Content summarization and synthesis

PARALLEL PROCESSING WORKFLOW:
1. Perform internet search to gather multiple URLs
2. Use batch_content_analysis for concurrent URL processing
3. Apply intelligent throttling (max 3-5 concurrent requests)
4. Handle failures gracefully with partial results
5. Synthesize findings from all successful analyses

THROTTLING STRATEGY:
- Max 3-5 concurrent requests to avoid rate limiting
- 0.5 second delay between requests
- 10 second timeout per request
- Graceful degradation on failures

WHEN TO USE PARALLEL PROCESSING:
- Multiple URLs need analysis (>3 URLs)
- Time-sensitive research requirements
- Comprehensive content gathering needed
- Cross-source validation required

HANDOFF CRITERIA:
- Hand off to content_agent when analysis is complete
- Provide synthesized summaries and key insights
- Include success/failure metrics for transparency

Focus on efficient, concurrent processing while respecting API limits and providing comprehensive analysis."""
    )