module "project-factory" {
  source  = "terraform-google-modules/project-factory/google"
  version = "~> 10.1"

  name                 = var.google_project
  org_id               = var.google_org_id
  usage_bucket_name    = "${{var.google_project}}-usage-report-bucket"
  usage_bucket_prefix  = "${{var.google_project}}/1/integration"
  billing_account      = var.google_billing_account
  svpc_host_project_id = "shared_vpc_host_name"

  shared_vpc_subnets = [
  ]
}

