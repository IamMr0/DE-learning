variable "filename" {
  type = string
}

variable "environment" {
  type = string
}

resource "local_file" "manifest" {
  filename        = var.filename
  content         = jsonencode({ environment = var.environment, dataset = "retail" })
  file_permission = "0644"
}

output "manifest" {
  value = local_file.manifest.filename
}
