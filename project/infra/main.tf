terraform {
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.5"
    }
  }
}

variable "environment" {
  type    = string
  default = "dev"
}

module "retail" {
  source      = "./modules/manifest"
  filename    = "${path.module}/../../.lab/infra/${var.environment}.json"
  environment = var.environment
}

output "manifest" {
  value = module.retail.manifest
}
