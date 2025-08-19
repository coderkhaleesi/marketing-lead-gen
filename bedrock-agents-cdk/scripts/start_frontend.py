#!/usr/bin/env python3
"""
Start Thrads.ai Streamlit Frontend
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Start Thrads.ai Streamlit Frontend')
    parser.add_argument('--profile', '-p', help='AWS profile to use')
    parser.add_argument('--region', '-r', help='AWS region to use')
    parser.add_argument('--port', type=int, default=8501, help='Port to bind to')
    
    args = parser.parse_args()
    print("🚀 Starting Thrads.ai Streamlit Frontend...")
    print(f"   Frontend will be available at: http://localhost:{args.port}")
    print("   Make sure Swarm Runtime is running on port 8080")
    if args.profile:
        print(f"   Using AWS profile: {args.profile}")
    if args.region:
        print(f"   Using AWS region: {args.region}")
    print("   Press Ctrl+C to stop")
    print()
    
    # Set environment variables
    env = os.environ.copy()
    env['PYTHONPATH'] = f"{project_root}:{env.get('PYTHONPATH', '')}"
    
    # Set AWS environment variables if provided
    if args.profile:
        env['AWS_PROFILE'] = args.profile
    
    if args.region:
        env['AWS_REGION'] = args.region
        env['AWS_DEFAULT_REGION'] = args.region
    
    # Start Streamlit with virtual environment
    try:
        # Use python -m streamlit to ensure it uses the virtual environment
        subprocess.run([
            "python3", "-m", "streamlit", "run", 
            str(project_root / "streamlit_app.py"),
            "--server.port", str(args.port),
            "--server.address", "localhost"
        ], env=env, cwd=project_root)
    except KeyboardInterrupt:
        print("\n👋 Frontend stopped!")
    except Exception as e:
        print(f"❌ Failed to start frontend: {e}")
        print("💡 Make sure you're in the virtual environment: source venv/bin/activate")