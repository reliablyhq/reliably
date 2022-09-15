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

  secret_data = var.otel_endpoint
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

  secret_data = var.oauth_github_client_secret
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
  provider                   = google-beta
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
        "run.googleapis.com/secrets"              = "secret-08e9d2ef:psql_uri,secret-5f9aaa69:psql_server_ssl_cert,secret-c8564c77:psql_client_ssl_cert,secret-670fe88c:psql_client_ssl_key,secret-df585cb8:otel_endpoint,secret-328dcbe7:otel_api_key,secret-09dff92b:session_key,secret-b2b3542e:oauth_github_client_id,secret-23068cf7:oauth_github_client_secret"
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
          name = "DATABASE_URL"
          value_from {
            secret_key_ref {
              name = "secret-08e9d2ef"
              key  = "latest"
            }
          }
        }
        env {
          name  = "DATABASE_WITH_SSL"
          value = "1"
        }
        env {
          name = "DATABASE_SSL_SERVER_CA_FILE"
          value_from {
            secret_key_ref {
              name = "secret-5f9aaa69"
              key  = "latest"
            }
          }
        }
        env {
          name = "DATABASE_SSL_CLIENT_CERT_FILE"
          value_from {
            secret_key_ref {
              name = "secret-c8564c77"
              key  = "latest"
            }
          }
        }
        env {
          name = "DATABASE_SSL_CLIENT_KEY_FILE"
          value_from {
            secret_key_ref {
              name = "secret-670fe88c"
              key  = "latest"
            }
          }
        }

        env {
          name  = "OTEL_ENABLED"
          value = "1"
        }
        env {
          name = "OTEL_EXPORTER_OTLP_ENDPOINT"
          value_from {
            secret_key_ref {
              name = "secret-df585cb8"
              key  = "latest"
            }
          }
        }
        env {
          name = "OTEL_EXPORTER_OTLP_HEADERS"
          value_from {
            secret_key_ref {
              name = "secret-328dcbe7"
              key  = "latest"
            }
          }
        }
        env {
          name = "SESSION_SECRET_KEY"
          value_from {
            secret_key_ref {
              name = "secret-09dff92b"
              key  = "latest"
            }
          }
        }
        env {
          name  = "OAUTH_GITHUB_ENABLED"
          value = "1"
        }
        env {
          name = "OAUTH_GITHUB_CLIENT_ID"
          value_from {
            secret_key_ref {
              name = "secret-b2b3542e"
              key  = "latest"
            }
          }
        }
        env {
          name = "OAUTH_GITHUB_CLIENT_SECRET"
          value_from {
            secret_key_ref {
              name = "secret-23068cf7"
              key  = "latest"
            }
          }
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

