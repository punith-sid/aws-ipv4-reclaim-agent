###############################################################################
# ipv4-reclaim-agent — Terraform module (Step-1 scaffold)
#
# Deploys the IAM role, Lambda runner, EventBridge schedule, SNS topic, and
# CloudWatch dashboard for the agent. Lambda code is uploaded as a zip built
# from src/ipv4_reclaim — see the README in this directory for the build step.
###############################################################################

terraform {
  required_version = ">= 1.6"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.40"
    }
  }
}

provider "aws" {
  region  = var.region
  profile = var.profile
}

###############################################################################
# IAM
###############################################################################
resource "aws_iam_role" "agent" {
  name               = "${var.name_prefix}-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
  tags               = var.tags
}

data "aws_iam_policy_document" "lambda_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role_policy" "readonly" {
  name   = "${var.name_prefix}-readonly"
  role   = aws_iam_role.agent.id
  policy = file("${path.module}/../../iam/readonly-policy.json")
}

resource "aws_iam_role_policy" "reclaim" {
  count  = var.enable_reclaim ? 1 : 0
  name   = "${var.name_prefix}-reclaim"
  role   = aws_iam_role.agent.id
  policy = file("${path.module}/../../iam/reclaim-policy.json")
}

###############################################################################
# Notification topic
###############################################################################
resource "aws_sns_topic" "notifications" {
  name = "${var.name_prefix}-notifications"
  tags = var.tags
}

###############################################################################
# Lambda runner (placeholder — code is built in Step 5)
###############################################################################
resource "aws_lambda_function" "agent" {
  function_name = "${var.name_prefix}-runner"
  role          = aws_iam_role.agent.arn
  runtime       = "python3.11"
  handler       = "ipv4_reclaim.lambda_handler.handler"
  timeout       = 900
  memory_size   = 512

  # Placeholder zip — replaced by `make package` in Step 5.
  filename         = "${path.module}/placeholder.zip"
  source_code_hash = filebase64sha256("${path.module}/placeholder.zip")

  environment {
    variables = {
      IPV4_RECLAIM_SNS_TOPIC_ARN = aws_sns_topic.notifications.arn
      IPV4_RECLAIM_RECLAIM_MODE  = var.enable_reclaim ? "1" : "0"
    }
  }

  tags = var.tags
}

###############################################################################
# Schedule
###############################################################################
resource "aws_cloudwatch_event_rule" "schedule" {
  name                = "${var.name_prefix}-schedule"
  schedule_expression = var.schedule_expression
  tags                = var.tags
}

resource "aws_cloudwatch_event_target" "schedule" {
  rule = aws_cloudwatch_event_rule.schedule.name
  arn  = aws_lambda_function.agent.arn
}

resource "aws_lambda_permission" "events" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.agent.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.schedule.arn
}
