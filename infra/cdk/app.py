"""AWS CDK app for ipv4-reclaim-agent (Step-1 scaffold).

Deploys the same resources as the Terraform module:

* IAM role (read-only by default)
* Lambda runner
* EventBridge schedule
* SNS notification topic

Lambda code is a placeholder until Step 5 lands the real handler.
"""

from __future__ import annotations

import json
from pathlib import Path

import aws_cdk as cdk
from aws_cdk import (
    Duration,
    Stack,
    aws_events as events,
    aws_events_targets as targets,
    aws_iam as iam,
    aws_lambda as _lambda,
    aws_sns as sns,
)
from constructs import Construct

ROOT = Path(__file__).resolve().parents[2]
IAM_DIR = ROOT / "iam"


class Ipv4ReclaimStack(Stack):
    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        name_prefix: str = "ipv4-reclaim",
        enable_reclaim: bool = False,
        schedule: str = "rate(1 day)",
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # --- SNS ---------------------------------------------------------
        topic = sns.Topic(
            self,
            "Notifications",
            topic_name=f"{name_prefix}-notifications",
        )

        # --- IAM role ----------------------------------------------------
        role = iam.Role(
            self,
            "AgentRole",
            role_name=f"{name_prefix}-role",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSLambdaBasicExecutionRole"
                ),
            ],
        )

        readonly_doc = iam.PolicyDocument.from_json(
            json.loads((IAM_DIR / "readonly-policy.json").read_text())
        )
        role.attach_inline_policy(
            iam.Policy(self, "ReadonlyPolicy", document=readonly_doc)
        )

        if enable_reclaim:
            reclaim_doc = iam.PolicyDocument.from_json(
                json.loads((IAM_DIR / "reclaim-policy.json").read_text())
            )
            role.attach_inline_policy(
                iam.Policy(self, "ReclaimPolicy", document=reclaim_doc)
            )

        # --- Lambda ------------------------------------------------------
        function = _lambda.Function(
            self,
            "Agent",
            function_name=f"{name_prefix}-runner",
            runtime=_lambda.Runtime.PYTHON_3_11,
            handler="ipv4_reclaim.lambda_handler.handler",
            # Placeholder until Step 5 produces a real bundle.
            code=_lambda.Code.from_inline(
                "def handler(event, context):\n"
                "    return {'status': 'placeholder — see Step 5'}\n"
            ),
            timeout=Duration.minutes(15),
            memory_size=512,
            role=role,
            environment={
                "IPV4_RECLAIM_SNS_TOPIC_ARN": topic.topic_arn,
                "IPV4_RECLAIM_RECLAIM_MODE": "1" if enable_reclaim else "0",
            },
        )

        # --- Schedule ----------------------------------------------------
        rule = events.Rule(
            self,
            "Schedule",
            rule_name=f"{name_prefix}-schedule",
            schedule=events.Schedule.expression(schedule),
        )
        rule.add_target(targets.LambdaFunction(function))

        # --- Outputs -----------------------------------------------------
        cdk.CfnOutput(self, "RoleArn", value=role.role_arn)
        cdk.CfnOutput(self, "LambdaName", value=function.function_name)
        cdk.CfnOutput(self, "SnsTopicArn", value=topic.topic_arn)


app = cdk.App()
Ipv4ReclaimStack(
    app,
    "Ipv4ReclaimStack",
    enable_reclaim=app.node.try_get_context("enable_reclaim") or False,
)
app.synth()
