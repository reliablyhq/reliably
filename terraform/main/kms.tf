module "kms" {
  depends_on = [
    google_service_account.reliably_job_sa
  ]
  source  = "terraform-google-modules/kms/google"
  version = "~> 2.2"

  project_id      = google_project.project.project_id
  keyring         = "verification"
  location        = "global"
  keys            = ["environment"]
  purpose         = "ENCRYPT_DECRYPT"
  prevent_destroy = true
  set_owners_for  = ["environment"]
  owners = [
    google_service_account.reliably_job_sa.email,
  ]
}
