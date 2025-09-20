#!/usr/bin/env python3
"""
Start Thrads.ai Swarm Runtime
"""

import sys
import os
import argparse
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / 'src'))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description='Start Thrads.ai Swarm Runtime')
    parser.add_argument('--profile', '-p', help='AWS profile to use')
    parser.add_argument('--region', '-r', help='AWS region to use')
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', type=int, default=8080,
                        help='Port to bind to')

    args = parser.parse_args()

    # Set AWS environment variables if provided
    if args.profile:
        os.environ['AWS_PROFILE'] = args.profile
        print(f"🔑 Using AWS profile: {args.profile}")

    if args.region:
        os.environ['AWS_REGION'] = args.region
        os.environ['AWS_DEFAULT_REGION'] = args.region
        print(f"🌍 Using AWS region: {args.region}")

        # Select correct model for region (inference profile id requires regional prefix)
        if args.region.startswith('us-'):
            model_id = 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'
        elif args.region.startswith('eu-'):
            model_id = 'eu.anthropic.claude-3-7-sonnet-20250219-v1:0'
        elif args.region.startswith('ap-'):
            model_id = 'ap.anthropic.claude-3-7-sonnet-20250219-v1:0'
        else:
            model_id = 'us.anthropic.claude-3-7-sonnet-20250219-v1:0'

        os.environ['BEDROCK_MODEL_ID'] = model_id
        # Keep Strands' model id in sync so downstream Strands components use the same model
        os.environ['STRANDS_MODEL_ID'] = model_id
        print(f"🤖 Selected model (inference profile id): {model_id}")

    try:
        from src.thrads.swarm_runtime import ThradsSwarmRuntime
        from bedrock_agentcore.runtime import BedrockAgentCoreApp

        print("🚀 Starting Thrads.ai Swarm Runtime...")
        print(
            f"   AgentCore will be available at: http://{args.host}:{args.port}")
        print(f"   Health check: http://{args.host}:{args.port}/ping")
        print("   Press Ctrl+C to stop")
        print()

        # Create runtime and app
        runtime = ThradsSwarmRuntime()
        app = BedrockAgentCoreApp()

        @app.entrypoint
        async def invoke(payload):
            """AgentCore entrypoint for swarm processing"""
            try:
                if isinstance(payload, dict):
                    user_input = payload.get("prompt", "Hello")
                else:
                    user_input = str(payload)

                result = runtime.process_request(user_input)
                yield {"swarm_result": result}

            except Exception as e:
                yield {"error": str(e)}

        app.run(host=args.host, port=args.port)

    except KeyboardInterrupt:
        print("\n👋 Swarm Runtime stopped!")
    except Exception as e:
        print(f"❌ Failed to start runtime: {e}")
        print("💡 Make sure you're in the virtual environment: source venv/bin/activate")
