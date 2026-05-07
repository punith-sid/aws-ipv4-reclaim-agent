output "role_arn" {
  description = "ARN of the IAM role used by the Lambda runner."
  value       = aws_iam_role.agent.arn
}

output "lambda_function_name" {
  description = "Name of the Lambda function."
  value       = aws_lambda_function.agent.function_name
}

output "sns_topic_arn" {
  description = "ARN of the SNS topic used for owner notifications."
  value       = aws_sns_topic.notifications.arn
}
