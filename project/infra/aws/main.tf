terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

variable "bucket_name" {
  type = string
}

variable "region" {
  type    = string
  default = "ap-southeast-1"
}

provider "aws" {
  region = var.region
}

resource "aws_s3_bucket" "retail" {
  bucket = var.bucket_name
}

resource "aws_s3_bucket_public_access_block" "retail" {
  bucket                  = aws_s3_bucket.retail.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "retail" {
  bucket = aws_s3_bucket.retail.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

data "aws_iam_policy_document" "reader" {
  statement {
    actions   = ["s3:GetObject"]
    resources = ["${aws_s3_bucket.retail.arn}/validated/*"]
  }
}

output "reader_policy_to_attach_to_a_workload_role" {
  value = data.aws_iam_policy_document.reader.json
}
