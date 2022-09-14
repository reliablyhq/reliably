resource "google_service_account" "backend-api" {
  project      = google_project.project.project_id
  account_id   = "backend-api"
  display_name = "Backend API service"
}

resource "google_secret_manager_secret_iam_member" "backend-api-reliably_db_uri-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/reliably_db_uri"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
}

resource "google_secret_manager_secret_iam_member" "backend-api-psql_server_ssl_cert-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/psql_server_ssl_cert"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
}

resource "google_secret_manager_secret_iam_member" "backend-api-reliably_db_cert-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/reliably_db_cert"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
}

resource "google_secret_manager_secret_iam_member" "backend-api-reliably_db_key-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/reliably_db_key"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
}

resource "google_secret_manager_secret_iam_member" "backend-api-reliably_otel_endpoint-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/reliably_otel_endpoint"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
}

resource "google_secret_manager_secret_iam_member" "backend-api-reliably_otel_api_key-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/reliably_otel_api_key"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
}

resource "google_secret_manager_secret_iam_member" "backend-api-reliably_session_key-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/reliably_session_key"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
}

resource "google_secret_manager_secret_iam_member" "backend-api-reliably_oauth_github_client_id-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/reliably_oauth_github_client_id"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
}

resource "google_secret_manager_secret_iam_member" "backend-api-reliably_oauth_github_client_secret-secret-iam" {
  provider = google-beta

  secret_id = "projects/${google_project.project.project_id}/secrets/reliably_oauth_github_client_secret"
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.backend-api.email}"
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
      service_account_name = google_service_account.backend-api.email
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
          value = "projects/${google_project.project.project_id}/secrets/reliably_db_uri/versions/latest"
        }
        env {
          name  = "DATABASE_SSL_SERVER_CA_FILE"
          value = "projects/${google_project.project.project_id}/secrets/psql_server_ssl_cert/versions/latest"
        }
        env {
          name  = "DATABASE_SSL_CLIENT_CERT_FILE"
          value = "projects/${google_project.project.project_id}/secrets/reliably_db_cert/versions/latest"
        }
        env {
          name  = "DATABASE_SSL_CLIENT_KEY_FILE"
          value = "projects/${google_project.project.project_id}/secrets/reliably_db_key/versions/latest"
        }

        env {
          name  = "OTEL_ENABLED"
          value = "1"
        }
        env {
          name  = "OTEL_EXPORTER_OTLP_ENDPOINT"
          value = "projects/${google_project.project.project_id}/secrets/reliably_otel_endpoint/versions/latest"
        }
        env {
          name  = "OTEL_EXPORTER_OTLP_HEADERS"
          value = "projects/${google_project.project.project_id}/secrets/reliably_otel_api_key/versions/latest"
        }
        env {
          name  = "SESSION_SECRET_KEY"
          value = "projects/${google_project.project.project_id}/secrets/reliably_session_key/versions/latest"
        }
        env {
          name  = "OAUTH_GITHUB_ENABLED"
          value = "1"
        }
        env {
          name  = "OAUTH_GITHUB_CLIENT_ID"
          value = "projects/${google_project.project.project_id}/secrets/reliably_oauth_github_client_id/versions/latest"
        }
        env {
          name  = "OAUTH_GITHUB_CLIENT_SECRET"
          value = "projects/${google_project.project.project_id}/secrets/reliably_oauth_github_client_secret/versions/latest"
        }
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
