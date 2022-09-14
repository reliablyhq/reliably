data "google_secret_manager_secret_version" "db_connection_name" {
  secret = "psql_connection_name"
}

resource "google_cloud_run_service" "backend_service" {
  name                       = "reliably-backend"
  location                   = var.google_region
  autogenerate_revision_name = true

  metadata {
    annotations = {
      "run.googleapis.com/ingress" = "internal-and-cloud-load-balancing"
    }
  }

  template {
    metadata {
      annotations = {
        "run.googleapis.com/launch-stage" = "BETA"
      }
    }
    spec {
      containers {
        image = var.image_name
        resources {
          limits = {
            "cpu"    = "1.0",
            "memory" = "256Mi"
          }
        }

        ports {
          container_port = 15550
        }

        env {
          name  = "LOG_FORMAT"
          value = "json"
        }
        env {
          name  = "HOSTNAME"
          value = "https://${var.domain}"
        }
        env {
          name  = "PROJECT_NAME"
          value = google_project.project.name
        }
        env {
          name  = "DATABASE_URL"
          value = var.domain
        }
        env {
          name  = "DATABASE_WITH_SSL"
          value = "1"
        }
        env {
          name  = "SQLALCHEMY_DATABASE_URI"
          value = "projects/${google_project.project.project_id}/secrets/psql_uri/versions/latest"
        }
        env {
          name  = "DATABASE_SSL_SERVER_CA_FILE"
          value = "projects/${google_project.project.project_id}/secrets/psql_server_ssl_cert/versions/latest"
        }
        env {
          name  = "DATABASE_SSL_CLIENT_CERT_FILE"
          value = "projects/${google_project.project.project_id}/secrets/psql_client_ssl_cert/versions/latest"
        }
        env {
          name  = "DATABASE_SSL_CLIENT_KEY_FILE"
          value = "projects/${google_project.project.project_id}/secrets/psql_client_ssl_key/versions/latest"
        }

        env {
          name  = "OTEL_ENABLED"
          value = "1"
        }
        env {
          name  = "OTEL_EXPORTER_OTLP_ENDPOINT"
          value = "projects/${google_project.project.project_id}/secrets/otel_endpoint/versions/latest"
        }
        env {
          name  = "OTEL_EXPORTER_OTLP_HEADERS"
          value = "projects/${google_project.project.project_id}/secrets/otel_api_key/versions/latest"
        }
        env {
          name  = "SESSION_SECRET_KEY"
          value = "projects/${google_project.project.project_id}/secrets/session_key/versions/latest"
        }
        env {
          name  = "OAUTH_GITHUB_ENABLED"
          value = "1"
        }
        env {
          name  = "OAUTH_GITHUB_CLIENT_ID"
          value = "projects/${google_project.project.project_id}/secrets/oauth_github_client_id/versions/latest"
        }
        env {
          name  = "OAUTH_GITHUB_CLIENT_SECRET"
          value = "projects/${google_project.project.project_id}/secrets/oauth_github_client_secret/versions/latest"
        }
      }
    }
    metadata {
      annotations = {
        # see https://github.com/hashicorp/terraform-provider-google/issues/6294
        "run.googleapis.com/vpc-access-egress"    = "private-ranges-only"
        "run.googleapis.com/vpc-access-connector" = "projects/${google_project.project.project_id}/locations/${var.google_region}/connectors/api"
        "run.googleapis.com/cloudsql-instances"   = google_secret_manager_secret_version.db_connection_name.secret_data
        "run.googleapis.com/client-name"          = "terraform"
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
