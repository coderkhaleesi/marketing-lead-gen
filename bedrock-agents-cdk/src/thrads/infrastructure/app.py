#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import aws_cdk as cdk
from src.thrads.infrastructure.bedrock_agents_cdk_stack import BedrockAgentsCdkStack
from config import ThradsConfig

app = cdk.App()

# Deploy to US East region with thrad-dev profile
BedrockAgentsCdkStack(
    app, 
    "BedrockAgentsCdkStack",
    env=cdk.Environment(
        region=ThradsConfig.AWS_REGION
    )
)

app.synth()