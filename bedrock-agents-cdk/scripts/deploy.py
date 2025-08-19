#!/usr/bin/env python3
"""
Thrads.ai Deployment Script
Configurable CDK deployment with AWS profile and region support
"""

import os
import sys
import subprocess
import argparse
from pathlib import Path

def deploy_infrastructure(environment: str, region: str, profile: str) -> bool:
    """Deploy CDK infrastructure with configurable profile and region"""
    try:
        print(f"🚀 Deploying Thrads.ai infrastructure...")
        print(f"   Environment: {environment}")
        print(f"   Region: {region}")
        print(f"   Profile: {profile}")
        
        # Set environment variables
        env = os.environ.copy()
        env.update({
            'AWS_PROFILE': profile,
            'AWS_REGION': region,
            'THRADS_ENVIRONMENT': environment,
            'CDK_DEFAULT_REGION': region,
            'CDK_DEFAULT_ACCOUNT': 'auto'
        })
        
        # Change to project root directory (Python CDK)
        project_root = Path(__file__).parent.parent
        os.chdir(project_root)
        
        # Check if this is a Python CDK project
        if not (project_root / 'cdk.json').exists():
            print(f"❌ CDK project not found. Missing cdk.json in {project_root}")
            return False
        
        # Install Python dependencies if needed
        if not (project_root / 'venv').exists():
            print("📦 Installing Python dependencies...")
            subprocess.run(['python3', '-m', 'pip', 'install', '-r', 'requirements.txt'], env=env, check=True)
        
        # Bootstrap CDK (if needed)
        print("🔧 Bootstrapping CDK...")
        bootstrap_cmd = [
            'cdk', 'bootstrap',
            f'--profile', profile,
            f'--region', region,
            '--app', 'python3 src/thrads/infrastructure/app.py'
        ]
        
        result = subprocess.run(bootstrap_cmd, env=env, check=False)
        if result.returncode != 0:
            print("⚠️  CDK bootstrap failed, but continuing with deployment...")
        
        # Deploy stack
        print("📦 Deploying CDK stack...")
        deploy_cmd = [
            'cdk', 'deploy',
            '--require-approval', 'never',
            f'--profile', profile,
            f'--region', region,
            '--app', 'python3 src/thrads/infrastructure/app.py'
        ]
        
        result = subprocess.run(deploy_cmd, env=env, check=True)
        
        print("✅ Infrastructure deployed successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ CDK deployment failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Deployment error: {e}")
        return False

def setup_isengard_profile(email: str, profile_name: str) -> bool:
    """Setup AWS profile using Isengard CLI credentials (optional)"""
    try:
        print(f"🔐 Setting up AWS profile '{profile_name}' with Isengard CLI...")
        
        # Check if isengardcli is available
        try:
            subprocess.run(['isengardcli', '--version'], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("❌ isengardcli not found. Please install it or use --profile with existing AWS profile")
            return False
        
        # Get credentials from isengardcli
        cmd = ["isengardcli", "creds", email]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        
        if result.returncode != 0:
            print(f"❌ Failed to get credentials from isengardcli: {result.stderr}")
            return False
        
        # Parse the output to extract credentials
        output_lines = result.stdout.strip().split('\n')
        credentials = {}
        
        for line in output_lines:
            if 'export AWS_ACCESS_KEY_ID=' in line:
                credentials['aws_access_key_id'] = line.split('=')[1].strip('"')
            elif 'export AWS_SECRET_ACCESS_KEY=' in line:
                credentials['aws_secret_access_key'] = line.split('=')[1].strip('"')
            elif 'export AWS_SESSION_TOKEN=' in line:
                credentials['aws_session_token'] = line.split('=')[1].strip('"')
        
        if not all(key in credentials for key in ['aws_access_key_id', 'aws_secret_access_key', 'aws_session_token']):
            print("❌ Failed to extract all required credentials from isengardcli output")
            return False
        
        # Configure AWS profile
        aws_config_dir = Path.home() / '.aws'
        aws_config_dir.mkdir(exist_ok=True)
        
        credentials_file = aws_config_dir / 'credentials'
        
        # Read existing credentials file
        existing_content = ""
        if credentials_file.exists():
            existing_content = credentials_file.read_text()
        
        # Remove existing profile section if it exists
        lines = existing_content.split('\n')
        new_lines = []
        skip_section = False
        
        for line in lines:
            if line.strip() == f'[{profile_name}]':
                skip_section = True
                continue
            elif line.strip().startswith('[') and line.strip() != f'[{profile_name}]':
                skip_section = False
            
            if not skip_section:
                new_lines.append(line)
        
        # Add new profile section
        new_lines.extend([
            f'[{profile_name}]',
            f'aws_access_key_id = {credentials["aws_access_key_id"]}',
            f'aws_secret_access_key = {credentials["aws_secret_access_key"]}',
            f'aws_session_token = {credentials["aws_session_token"]}',
            ''
        ])
        
        # Write updated credentials file
        credentials_file.write_text('\n'.join(new_lines))
        
        print(f"✅ AWS profile '{profile_name}' configured successfully")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Isengard CLI command failed: {e}")
        return False
    except Exception as e:
        print(f"❌ Failed to setup AWS profile: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Deploy Thrads.ai infrastructure')
    parser.add_argument('--profile', '-p', 
                       help='AWS profile to use (e.g., default, my-profile)')
    parser.add_argument('--region', '-r', default='us-east-1',
                       help='AWS region (default: us-east-1)')
    parser.add_argument('--environment', '-e', default='development',
                       choices=['development', 'staging', 'production'],
                       help='Deployment environment (default: development)')
    
    # Isengard-specific options
    parser.add_argument('--isengard-email', 
                       help='Isengard email for credential setup (optional)')
    parser.add_argument('--isengard-profile', 
                       help='Profile name for Isengard credentials (optional)')
    
    # Control options
    parser.add_argument('--skip-profile-setup', action='store_true',
                       help='Skip AWS profile setup')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be deployed without actually deploying')
    
    args = parser.parse_args()
    
    # Determine profile to use
    if args.profile:
        profile_name = args.profile
    elif args.isengard_profile:
        profile_name = args.isengard_profile
    else:
        # Default profile mapping for environments
        profile_mapping = {
            'development': 'default',
            'staging': 'staging', 
            'production': 'production'
        }
        profile_name = profile_mapping[args.environment]
    
    print(f"🎯 Thrads.ai CDK Deployment")
    print(f"   Environment: {args.environment}")
    print(f"   Region: {args.region}")
    print(f"   Profile: {profile_name}")
    if args.dry_run:
        print(f"   Mode: DRY RUN")
    print()
    
    # Setup Isengard profile if requested
    if args.isengard_email and not args.skip_profile_setup:
        isengard_profile = args.isengard_profile or f'isengard-{args.environment}'
        if not setup_isengard_profile(args.isengard_email, isengard_profile):
            print("❌ Failed to setup Isengard profile")
            sys.exit(1)
        profile_name = isengard_profile
    
    # Dry run mode
    if args.dry_run:
        print("🔍 DRY RUN - Would execute:")
        print(f"   cdk bootstrap --profile {profile_name} --region {args.region} --app 'python3 src/thrads/infrastructure/app.py'")
        print(f"   cdk deploy --profile {profile_name} --region {args.region} --app 'python3 src/thrads/infrastructure/app.py'")
        print("✅ Dry run completed")
        return
    
    # Deploy infrastructure
    if not deploy_infrastructure(args.environment, args.region, profile_name):
        print("❌ Failed to deploy infrastructure")
        sys.exit(1)
    
    print()
    print("🎉 Deployment completed successfully!")
    print(f"   AWS Profile: {profile_name}")
    print(f"   Environment: {args.environment}")
    print(f"   Region: {args.region}")
    print()
    print("📋 Next steps:")
    print("   1. Start runtime: python scripts/start_runtime.py")
    print("   2. Start frontend: python scripts/start_frontend.py")

if __name__ == '__main__':
    main()