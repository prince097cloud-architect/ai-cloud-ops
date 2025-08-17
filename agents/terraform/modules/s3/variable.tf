variable "bucket_name" {
  description = "Unique name for the S3 bucket"
  type        = string
}

variable "force_destroy" {
  description = "Delete all objects on bucket destroy"
  type        = bool
  default     = false
}

variable "versioning" {
  description = "Enable versioning"
  type        = bool
  default     = true
}

variable "block_public_access" {
  description = "Block all public access"
  type        = bool
  default     = true
}
variable "tags" {
  description = "Tags to apply to the S3 bucket"
  type        = string
}
variable "region" {
  type = string
  description = "AWS region to deploy in"
}
