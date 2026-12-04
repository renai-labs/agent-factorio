variable "region" {
  type        = string
  description = "The region of the assets bucket."
}

variable "assets_bucket" {
  type        = string
  description = "The S3 bucket behind cdn.useren.ai. The template sync role replaces templates/catalog.json in it."
}

variable "github_repository" {
  type        = string
  description = "This repository as GitHub's OIDC subject names it, for example renai-labs@249728098/agent-factorio@1483280711."
}

variable "github_environment" {
  type        = string
  default     = "catalog"
  description = "GitHub environment the template sync job runs in. Only that environment can assume the role."
}
