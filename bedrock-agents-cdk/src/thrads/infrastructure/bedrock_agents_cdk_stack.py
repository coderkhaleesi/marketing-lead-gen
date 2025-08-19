from aws_cdk import (
    Stack,
    Duration,
    CfnOutput,
    RemovalPolicy,
)
from aws_cdk import aws_lambda as _lambda
from aws_cdk import aws_iam as iam
from aws_cdk import aws_dynamodb as dynamodb
from aws_cdk import aws_s3 as s3
from constructs import Construct

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

from config import ThradsConfig

class BedrockAgentsCdkStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # DynamoDB Tables
        trends_table = dynamodb.Table(
            self, "TrendsTable",
            table_name=ThradsConfig.TRENDS_TABLE,
            partition_key=dynamodb.Attribute(
                name="trend_id", 
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,
            time_to_live_attribute="ttl"
        )
        
        prospects_table = dynamodb.Table(
            self, "ProspectsTable",
            table_name=ThradsConfig.PROSPECTS_TABLE,
            partition_key=dynamodb.Attribute(
                name="prospect_id", 
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,
            time_to_live_attribute="ttl"
        )
        
        email_campaigns_table = dynamodb.Table(
            self, "EmailCampaignsTable",
            table_name=ThradsConfig.EMAIL_CAMPAIGNS_TABLE,
            partition_key=dynamodb.Attribute(
                name="email_id", 
                type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,
            time_to_live_attribute="ttl"
        )
        
        # S3 Bucket with security best practices
        brand_knowledge_bucket = s3.Bucket(
            self, "BrandKnowledgeBucket",
            bucket_name=ThradsConfig.BRAND_KNOWLEDGE_BUCKET,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
            versioned=False,
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            enforce_ssl=True
        )
        
        # IAM role for Lambda functions with least privilege
        lambda_execution_role = iam.Role(
            self, "LambdaExecutionRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSLambdaBasicExecutionRole"
                )
            ]
        )
        
        # Specific Bedrock permissions (least privilege)
        lambda_execution_role.add_to_policy(
            iam.PolicyStatement(
                effect=iam.Effect.ALLOW,
                actions=[
                    "bedrock:InvokeModel",
                    "bedrock:InvokeModelWithResponseStream"
                ],
                resources=[
                    f"arn:aws:bedrock:{ThradsConfig.BEDROCK_REGION}::foundation-model/{ThradsConfig.BEDROCK_MODEL_ID}"
                ]
            )
        )
        
        # Add AgentCore Runtime permissions
        lambda_execution_role.add_to_policy(
            iam.PolicyStatement(
                effect=iam.Effect.ALLOW,
                actions=[
                    "bedrock-agent-runtime:InvokeAgent",
                    "bedrock-agent:GetAgent",
                    "bedrock-agent:ListAgents"
                ],
                resources=["*"]  # AgentCore requires broad access
            )
        )
        
        # Grant permissions
        trends_table.grant_read_write_data(lambda_execution_role)
        prospects_table.grant_read_write_data(lambda_execution_role)
        email_campaigns_table.grant_read_write_data(lambda_execution_role)
        brand_knowledge_bucket.grant_read_write(lambda_execution_role)

        # Environment variables (no sensitive data)
        common_env = {
            "PYTHONPATH": "/var/runtime:/opt/python",
            "TRENDS_TABLE": trends_table.table_name,
            "PROSPECTS_TABLE": prospects_table.table_name,
            "EMAIL_CAMPAIGNS_TABLE": email_campaigns_table.table_name,
            "BRAND_KNOWLEDGE_BUCKET": brand_knowledge_bucket.bucket_name,
            "LOG_LEVEL": "INFO"
        }

        # AgentCore Runtime deployment - no Lambda functions in CDK
        # Agents deployed separately using bedrock_agentcore_starter_toolkit

        # Stack Outputs
        CfnOutput(
            self, "TrendsTableName", 
            value=trends_table.table_name,
            description="DynamoDB table for trends data"
        )
        CfnOutput(
            self, "ProspectsTableName", 
            value=prospects_table.table_name,
            description="DynamoDB table for prospects data"
        )
        CfnOutput(
            self, "EmailCampaignsTableName", 
            value=email_campaigns_table.table_name,
            description="DynamoDB table for email campaigns"
        )
        CfnOutput(
            self, "BrandKnowledgeBucketName", 
            value=brand_knowledge_bucket.bucket_name,
            description="S3 bucket for brand knowledge"
        )
        CfnOutput(
            self, "LambdaExecutionRoleArn", 
            value=lambda_execution_role.role_arn,
            description="IAM role for AgentCore Runtime agents"
        )