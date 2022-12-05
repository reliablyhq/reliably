resource "google_service_account" "reliably_job_sa" {
  project      = data.google_project.project.number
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
  project = data.google_project.project.number
}

resource "google_service_account" "plan_sched_sa" {
  project      = data.google_project.project.number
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
  project = data.google_project.project.number
}
