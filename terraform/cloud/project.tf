resource "random_string" "project_name" {
  length  = 25
  special = false
}

resource "google_project" "project" {
  name            = random_string.project_name.result
  project_id      = random_string.project_name.result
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
  ])

  service = each.key

  project = google_project.project.project_id
}

module "vpc" {
  source  = "terraform-google-modules/network/google"
  version = "~> 4.0"

  project_id   = google_project.project.project_id
  network_name = "${google_project.project.project_id}-vpc"
  routing_mode = "GLOBAL"

  depends_on = [google_project_service.service]

  subnets = [
    {
      subnet_name   = "${google_project.project.project_id}-subnet"
      subnet_ip     = "10.10.10.0/24"
      subnet_region = var.google_region
    }
  ]
}

resource "google_compute_global_address" "private_ip_address" {
  project       = google_project.project.project_id
  name          = "private-ip-address"
  purpose       = "VPC_PEERING"
  address_type  = "INTERNAL"
  prefix_length = 16
  network       = module.vpc.network_id
}

resource "google_service_networking_connection" "private_vpc_connection" {
  network                 = module.vpc.network_id
  service                 = "servicenetworking.googleapis.com"
  reserved_peering_ranges = [google_compute_global_address.private_ip_address.name]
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
