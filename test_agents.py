#!/usr/bin/env python3
"""
Test script for Thrads.ai agents
Validates configuration, imports, and basic functionality
"""

import sys
import os
import logging
from typing import Dict, Any

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_config():
    """Test configuration import and values"""
    try:
        from config import ThradsConfig
        
        # Test required attributes
        assert hasattr(ThradsConfig, 'BEDROCK_MODEL_ID')
        assert hasattr(ThradsConfig, 'AWS_REGION')
        assert hasattr(ThradsConfig, 'TRENDS_TABLE')
        
        # Test model ID format
        assert ThradsConfig.BEDROCK_MODEL_ID.startswith('us.anthropic.claude')
        
        print("✅ Configuration test passed")
        return True
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_agent_imports():
    """Test agent imports"""
    agents_to_test = [
        'bedrock-agents-cdk.lambda.campaign_orchestrator.campaign_orchestrator',
        'bedrock-agents-cdk.lambda.trend_acquisition_agent.trend_acquisition_agent',
        'bedrock-agents-cdk.lambda.trend_scoring_agent.trend_scoring_agent',
        'bedrock-agents-cdk.lambda.search_agent.search_agent',
        'bedrock-agents-cdk.lambda.copy_generation_agent.copy_generation_agent'
    ]
    
    passed = 0
    for agent_module in agents_to_test:
        try:
            # Test import without executing
            agent_name = agent_module.split('.')[-1]
            print(f"Testing {agent_name}...")
            
            # Basic syntax check
            with open(f"bedrock-agents-cdk/lambda/{agent_name.replace('_agent', '_agent')}/{agent_name}.py", 'r') as f:
                code = f.read()
                compile(code, f"{agent_name}.py", 'exec')
            
            print(f"✅ {agent_name} syntax valid")
            passed += 1
        except Exception as e:
            print(f"❌ {agent_module} failed: {e}")
    
    print(f"Agent imports: {passed}/{len(agents_to_test)} passed")
    return passed == len(agents_to_test)

def test_cdk_stack():
    """Test CDK stack configuration"""
    try:
        # Test CDK imports
        from aws_cdk import Stack, Duration, CfnOutput, RemovalPolicy
        from aws_cdk import aws_lambda as _lambda
        from aws_cdk import aws_iam as iam
        from aws_cdk import aws_dynamodb as dynamodb
        from aws_cdk import aws_s3 as s3
        from constructs import Construct
        
        print("✅ CDK imports successful")
        
        # Test stack file syntax
        with open("bedrock-agents-cdk/bedrock_agents_cdk/bedrock_agents_cdk_stack.py", 'r') as f:
            code = f.read()
            compile(code, "bedrock_agents_cdk_stack.py", 'exec')
        
        print("✅ CDK stack syntax valid")
        return True
    except Exception as e:
        print(f"❌ CDK stack test failed: {e}")
        return False

def test_requirements():
    """Test requirements files"""
    req_files = [
        "bedrock-agents-cdk/requirements.txt",
        "bedrock-agents-cdk/lambda/campaign_orchestrator/requirements.txt",
        "bedrock-agents-cdk/lambda/trend_acquisition_agent/requirements.txt",
        "bedrock-agents-cdk/lambda/trend_scoring_agent/requirements.txt",
        "bedrock-agents-cdk/lambda/search_agent/requirements.txt",
        "bedrock-agents-cdk/lambda/copy_generation_agent/requirements.txt"
    ]
    
    passed = 0
    for req_file in req_files:
        try:
            with open(req_file, 'r') as f:
                content = f.read().strip()
                assert content, f"Empty requirements file: {req_file}"
                assert 'strands-agents' in content or 'aws-cdk-lib' in content
            
            print(f"✅ {req_file} valid")
            passed += 1
        except Exception as e:
            print(f"❌ {req_file} failed: {e}")
    
    print(f"Requirements: {passed}/{len(req_files)} passed")
    return passed == len(req_files)

def main():
    """Run all tests"""
    print("🧪 Testing Thrads.ai Agent Configuration")
    print("=" * 50)
    
    tests = [
        ("Configuration", test_config),
        ("Agent Syntax", test_agent_imports),
        ("CDK Stack", test_cdk_stack),
        ("Requirements", test_requirements)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running {test_name} test...")
        if test_func():
            passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} passed")
    
    if passed == total:
        print("🎉 All tests passed! Ready for deployment.")
        return 0
    else:
        print("❌ Some tests failed. Please fix issues before deployment.")
        return 1

if __name__ == "__main__":
    sys.exit(main())