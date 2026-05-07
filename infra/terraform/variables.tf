variable "name_prefix" {
  description = "Prefix applied to every resource name."
  type        = string
  default     = "ipv4-reclaim"
}

variable "region" {
  description = "AWS region to deploy into."
  type        = string
  default     = "us-east-1"
}

variable "profile" {
  description = "AWS named profile to use (optional)."
  type        = string
  default     = null
}

variable "enable_reclaim" {
  description = "Attach the reclaim policy. Leave false until you are ready to release IPs."
  type        = bool
  default     = false
}

variable "schedule_expression" {
  description = "EventBridge schedule expression for the periodic scan."
  type        = string
  default     = "rate(1 day)"
}

variable "tags" {
  description = "Tags applied to all resources."
  type        = map(string)
  default = {
    ManagedBy = "ipv4-reclaim-agent"
    Project   = "aws-ipv4-reclaim-agent"
  }
}
