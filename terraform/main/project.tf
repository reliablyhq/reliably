resource "google_folder" "root-folder" {
  display_name = var.google_root_folder_name
  parent       = "organizations/${var.google_org_id}"
}

resource "google_folder" "services-folder" {
  depends_on = [
    google_folder.root-folder,
  ]
  display_name = "services"
  parent       = google_folder.root-folder.id
}

resource "google_folder" "cloud-folder" {
  depends_on = [
    google_folder.root-folder,
  ]
  display_name = "cloud"
  parent       = google_folder.root-folder.id
}

resource "google_folder" "active-orgs-folder" {
  depends_on = [
    google_folder.cloud-folder,
  ]
  display_name = "jobs"
  parent       = google_folder.cloud-folder.id
}

resource "google_project" "project" {
  depends_on = [
    google_folder.services-folder,
  ]
  name            = var.google_project
  project_id      = var.google_project
  billing_account = var.google_billing_acount
  folder_id       = google_folder.services-folder.id
  skip_delete     = true
}

resource "google_project" "cloud_project" {
  depends_on = [
    google_folder.cloud-folder,
  ]
  name            = var.google_cloud_project
  project_id      = var.google_cloud_project
  billing_account = var.google_billing_acount
  folder_id       = google_folder.cloud-folder.id
  skip_delete     = true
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
    "cloudtrace.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "cloudscheduler.googleapis.com",
    "containerscanning.googleapis.com",
    "ondemandscanning.googleapis.com",
    "cloudbuild.googleapis.com",
    "cloudfunctions.googleapis.com"
  ])

  service = each.key

  project = google_project.project.project_id
}

resource "google_project_service" "cloud_service" {
  for_each = toset([
    "compute.googleapis.com",
    "iam.googleapis.com",
    "container.googleapis.com",
    "servicenetworking.googleapis.com",
    "vpcaccess.googleapis.com",
    "run.googleapis.com",
    "monitoring.googleapis.com",
    "secretmanager.googleapis.com",
    "cloudkms.googleapis.com",
  ])

  service = each.key

  project = google_project.cloud_project.project_id
}
