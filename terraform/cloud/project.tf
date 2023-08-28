resource "random_string" "project_name" {
  length           = 20
  upper            = false
  special          = true
  override_special = "-"
}

resource "google_project" "project" {
  name            = "cloud-${random_string.project_name.result}"
  project_id      = "cloud-${random_string.project_name.result}"
  billing_account = var.google_billing_acount
  folder_id       = var.pool_folder_id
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
    "cloudbuild.googleapis.com",
    "cloudfunctions.googleapis.com"
  ])

  service = each.key

  project = google_project.project.project_id
}


resource "google_service_account" "reliably_job_sa" {
  project      = google_project.project.project_id
  account_id   = "plan-job"
  display_name = "Plan Runner"
  description  = "Associated to the cloud run job running a Reliably plan"
}

resource "google_project_iam_member" "reliably_job_sa" {
  for_each = toset([
    "roles/secretmanager.secretAccessor",
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.reliably_job_sa.email}"
  project = google_project.project.project_id
}

resource "google_service_account" "plan_sched_sa" {
  project      = google_project.project.project_id
  account_id   = "plan-scheduler"
  display_name = "Plan Scheduler"
  description  = "Used to call the cloud run jobs running Reliably plans"
}

resource "google_project_iam_member" "plan_sched_sa" {
  for_each = toset([
    "roles/run.invoker",
    "roles/iam.serviceAccountUser",
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.plan_sched_sa.email}"
  project = google_project.project.project_id
}
