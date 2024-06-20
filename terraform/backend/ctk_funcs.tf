resource "random_id" "default" {
  byte_length = 8

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}

resource "google_storage_bucket" "default" {
  name                        = "${random_id.default.hex}-rbly-ctk-source"
  location                    = "US"
  uniform_bucket_level_access = true
}

data "archive_file" "default" {
  type        = "zip"
  output_path = "/tmp/ctk-release-checker-function-source.zip"
  source_dir  = "../../ctk/release-checker/"
}

resource "google_storage_bucket_object" "app" {
  name   = "ctk-release-checker-function-source.zip"
  bucket = google_storage_bucket.default.name
  source = data.archive_file.default.output_path
}

resource "random_password" "release_checher_sa_suffix" {
  length  = 8
  special = false
  upper   = false

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}

resource "google_service_account" "release_checher_sa" {
  project      = data.google_project.project.number
  account_id   = "releases-checker-${random_password.release_checher_sa_suffix.result}"
  display_name = "Chaos Toolkit Releases Checker"
}

resource "google_cloudfunctions2_function" "relchecker" {
  depends_on = [
    google_service_account.release_checher_sa
  ]

  name        = "ctk-release-checker"
  location    = var.google_region
  description = "Release checker for the Chaos Toolkit"

  build_config {
    runtime     = "python311"
    entry_point = "release" # Set the entry point
    source {
      storage_source {
        bucket = google_storage_bucket.default.name
        object = google_storage_bucket_object.app.name
      }
    }
  }

  service_config {
    min_instance_count             = 0
    max_instance_count             = 30
    available_memory               = "256M" # minimum required per https://cloud.google.com/run/docs/configuring/services/memory-limits
    timeout_seconds                = 60
    ingress_settings               = "ALLOW_INTERNAL_AND_GCLB"
    all_traffic_on_latest_revision = true
    service_account_email          = google_service_account.release_checher_sa.email
  }


  lifecycle {
    replace_triggered_by = [
      google_storage_bucket_object.app
    ]
  }
}

resource "google_cloud_run_service_iam_member" "public_access" {
  depends_on = [
    google_cloudfunctions2_function.relchecker
  ]

  location = google_cloudfunctions2_function.relchecker.location
  service  = google_cloudfunctions2_function.relchecker.name
  role     = "roles/run.invoker"
  member   = "allUsers"

  lifecycle {
    replace_triggered_by = [
      google_cloudfunctions2_function.relchecker
    ]
  }
}

resource "google_compute_region_network_endpoint_group" "ctk_release_service" {
  depends_on = [
    google_cloudfunctions2_function.relchecker
  ]
  name                  = "ctk-release-check-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.google_region
  cloud_function {
    function = google_cloudfunctions2_function.relchecker.name
  }
}

output "function_uri" {
  value = google_cloudfunctions2_function.relchecker.service_config[0].uri
}
