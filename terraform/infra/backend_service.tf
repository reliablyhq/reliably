resource "google_cloud_run_service" "backend_service" {
  name                       = "reliably-backend"
  location                   = var.google_region
  autogenerate_revision_name = true
  template {
    metadata {
      annotations = {
        "run.googleapis.com/ingress"              = "internal-and-cloud-load-balancing"
        "run.googleapis.com/vpc-access-egress"    = "all-traffic"
        "run.googleapis.com/vpc-access-connector" = google_vpc_access_connector.connector.id
        # "run.googleapis.com/launch-stage" = "BETA"
      }
    }
    spec {
      containers {
        # TODO: replace with image name variable once that image is working
        # image = var.image_name
        image = "gcr.io/cloudrun/hello"
        resources {
          limits = {
            "cpu"    = "1.0",
            "memory" = "256Mi"
          }
        }

        ports {
          container_port = 15550
        }

        # env {
        #   name  = "PROJECT_ID"
        #   value = var.google_project
        # }

      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }
}

resource "google_compute_region_network_endpoint_group" "backend_service" {
  name                  = "reliably-backend-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.google_region
  cloud_run {
    service = google_cloud_run_service.backend_service.name
  }
}



data "google_iam_policy" "noauth" {
  binding {
    role    = "roles/run.invoker"
    members = ["allUsers"]
  }
}

resource "google_cloud_run_service_iam_policy" "noauth" {
  location = google_cloud_run_service.backend_service.location
  project  = google_cloud_run_service.backend_service.project
  service  = google_cloud_run_service.backend_service.name

  policy_data = data.google_iam_policy.noauth.policy_data
}