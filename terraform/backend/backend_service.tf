data "google_secret_manager_secret_version" "db_connection_name" {
  secret = "psql_connection_name"
}

resource "google_secret_manager_secret" "otel_endpoint" {
  secret_id = "otel_endpoint"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "otel_endpoint_version" {
  secret = google_secret_manager_secret.otel_endpoint.id

  secret_data = "var.otel_endpoint"
}

resource "google_secret_manager_secret" "otel_api_key" {
  secret_id = "otel_api_key"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "otel_api_key_version" {
  secret = google_secret_manager_secret.otel_api_key.id

  secret_data = var.otel_api_key
}

resource "google_secret_manager_secret" "oauth_github_client_id" {
  secret_id = "oauth_github_client_id"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "oauth_github_client_id_version" {
  secret = google_secret_manager_secret.oauth_github_client_id.id

  secret_data = var.oauth_github_client_id
}

resource "google_secret_manager_secret" "oauth_github_client_secret" {
  secret_id = "oauth_github_client_secret"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "oauth_github_client_secret_version" {
  secret = google_secret_manager_secret.oauth_github_client_secret.id

  secret_data = "var.oauth_github_client_secret"
}

resource "google_secret_manager_secret" "session_key" {
  secret_id = "session_key"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "session_key_version" {
  secret = google_secret_manager_secret.session_key.id

  secret_data = var.session_key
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
        # see https://github.com/hashicorp/terraform-provider-google/issues/6294
        "run.googleapis.com/vpc-access-egress"    = "private-ranges-only"
        "run.googleapis.com/vpc-access-connector" = "projects/${data.google_project.project.project_id}/locations/${var.google_region}/connectors/api"
        "run.googleapis.com/cloudsql-instances"   = data.google_secret_manager_secret_version.db_connection_name.secret_data
        "run.googleapis.com/client-name"          = "terraform"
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
          value = data.google_project.project.name
        }
        env {
          name  = "DATABASE_URL"
          value = "projects/${data.google_project.project.project_id}/secrets/psql_uri/versions/latest"
        }
        env {
          name  = "DATABASE_WITH_SSL"
          value = "1"
        }
        env {
          name  = "DATABASE_SSL_SERVER_CA_FILE"
          value = "projects/${data.google_project.project.project_id}/secrets/psql_server_ssl_cert/versions/latest"
        }
        env {
          name  = "DATABASE_SSL_CLIENT_CERT_FILE"
          value = "projects/${data.google_project.project.project_id}/secrets/psql_client_ssl_cert/versions/latest"
        }
        env {
          name  = "DATABASE_SSL_CLIENT_KEY_FILE"
          value = "projects/${data.google_project.project.project_id}/secrets/psql_client_ssl_key/versions/latest"
        }

        env {
          name  = "OTEL_ENABLED"
          value = "1"
        }
        env {
          name  = "OTEL_EXPORTER_OTLP_ENDPOINT"
          value = "projects/${data.google_project.project.project_id}/secrets/otel_endpoint/versions/latest"
        }
        env {
          name  = "OTEL_EXPORTER_OTLP_HEADERS"
          value = "projects/${data.google_project.project.project_id}/secrets/otel_api_key/versions/latest"
        }
        env {
          name  = "SESSION_SECRET_KEY"
          value = "projects/${data.google_project.project.project_id}/secrets/session_key/versions/latest"
        }
        env {
          name  = "OAUTH_GITHUB_ENABLED"
          value = "1"
        }
        env {
          name  = "OAUTH_GITHUB_CLIENT_ID"
          value = "projects/${data.google_project.project.project_id}/secrets/oauth_github_client_id/versions/latest"
        }
        env {
          name  = "OAUTH_GITHUB_CLIENT_SECRET"
          value = "projects/${data.google_project.project.project_id}/secrets/oauth_github_client_secret/versions/latest"
        }
        env {
          name  = "CRYPTO_PROVIDER"
          value = "none"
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
