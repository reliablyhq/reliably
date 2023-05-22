resource "google_service_account" "reliably_job_sa" {
  project      = google_project.project.project_id
  account_id   = "plan-job"
  display_name = "Plan Runner"
  description  = "Associated to the cloud run job running a Reliably plan"
}


resource "google_project_iam_member" "reliably_job_sa" {
  for_each = toset([
    "roles/secretmanager.secretAccessor",
    "roles/cloudtrace.agent",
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

resource "google_service_account" "reliably_migration_sa" {
  project      = google_project.project.project_id
  account_id   = "migration-job"
  display_name = "Migration Job"
  description  = "Associated to the cloud run job running a Backend migration"
}


resource "google_project_iam_member" "reliably_migration_sa" {
  for_each = toset([
    "roles/secretmanager.secretAccessor",
    "roles/cloudsql.client",
    "roles/iam.serviceAccountUser",
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.reliably_migration_sa.email}"
  project = google_project.project.project_id
}

resource "google_service_account" "reliably_pypi_registry_sa" {
  project      = google_project.project.project_id
  account_id   = "reliably-pypi"
  display_name = "Python package user"
  description  = "Allow to create and manage Python packages in private registries"
}


resource "google_project_iam_member" "reliably_pypi_registry_sa" {
  for_each = toset([
    "roles/artifactregistry.writer",
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.reliably_pypi_registry_sa.email}"
  project = google_project.project.project_id
}
