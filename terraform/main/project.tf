resource "google_project" "project" {
  name            = var.google_project
  project_id      = var.google_project
  org_id          = var.google_org_id
  billing_account = var.google_billing_acount
}

resource "google_project_service" "service" {
  for_each = toset([
    "compute.googleapis.com",
    "iam.googleapis.com",
    "container.googleapis.com",
    "servicenetworking.googleapis.com",
    "vpcaccess.googleapis.com",
    "run.googleapis.com",
    "monitoring.googleapis.com",
    "secretmanager.googleapis.com",
    "sqladmin.googleapis.com",
    "sql-component.googleapis.com",
    "cloudkms.googleapis.com",
    "artifactregistry.googleapis.com",
    "cloudtrace.googleapis.com"
  ])

  service = each.key

  project = google_project.project.project_id
}
