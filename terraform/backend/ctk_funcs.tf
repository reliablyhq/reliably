resource "random_id" "default" {
  byte_length = 8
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

resource "google_storage_bucket_object" "object" {
  name   = "ctk-release-checker-function-source.zip"
  bucket = google_storage_bucket.default.name
  source = data.archive_file.default.output_path
}

resource "google_cloudfunctions2_function" "default" {
  name        = "ctk-release-checker"
  location    = "us-central1"
  description = "Release checker for the Chaos Toolkit"

  build_config {
    runtime     = "python311"
    entry_point = "release" # Set the entry point
    source {
      storage_source {
        bucket = google_storage_bucket.default.name
        object = google_storage_bucket_object.object.name
      }
    }
  }

  service_config {
    max_instance_count = 1
    available_memory   = "512M" # minimum required per https://cloud.google.com/run/docs/configuring/services/memory-limits
    timeout_seconds    = 60
  }
}

resource "google_compute_region_network_endpoint_group" "ctk_release_service" {
  depends_on = [
    google_cloudfunctions2_function.default
  ]
  name                  = "ctk-release-checker-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.google_region
  cloud_function {
    function = google_cloudfunctions2_function.default.name
  }
}

output "function_uri" {
  value = google_cloudfunctions2_function.default.service_config[0].uri
}
