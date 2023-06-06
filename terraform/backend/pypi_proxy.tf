
resource "random_password" "proxy_sa_suffix" {
  length  = 8
  special = false
  upper   = false

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}

resource "google_service_account" "proxy_sa" {
  project      = data.google_project.project.number
  account_id   = "proxy-service-${random_password.proxy_sa_suffix.result}"
  display_name = "Pypi proxy service Cloud Run"
}

resource "google_project_iam_member" "proxy_sa" {
  depends_on = [
    google_project_iam_custom_role.custom_secret_role
  ]
  for_each = toset([
    "roles/secretmanager.secretAccessor",
    "roles/cloudsql.client",
    "roles/artifactregistry.reader",
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.proxy_sa.email}"
  project = data.google_project.project.number
}

resource "google_project_iam_binding" "proxy_sa_secret_role" {
  depends_on = [
    google_project_iam_custom_role.custom_secret_role,
    google_project_iam_member.proxy_sa
  ]
  role = google_project_iam_custom_role.custom_secret_role.name
  members = [
    "serviceAccount:${google_service_account.proxy_sa.email}"
  ]
  project = data.google_project.project.number
}

resource "google_secret_manager_secret" "proxy_gcp_access_token" {
  secret_id = "proxy_gcp_access_token"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "proxy_gcp_access_token_version" {
  secret = google_secret_manager_secret.proxy_gcp_access_token.id

  secret_data = var.proxy_gcp_access_token
}

resource "google_cloud_run_service" "proxy_service" {
  provider                   = google-beta
  name                       = "reliably-proxy"
  location                   = var.google_region
  autogenerate_revision_name = true
  depends_on = [
    null_resource.delay,
    google_project_iam_member.proxy_sa
  ]

  metadata {
    annotations = {
      "run.googleapis.com/launch-stage" = "BETA"
      "run.googleapis.com/ingress"      = "internal-and-cloud-load-balancing"
      "run.googleapis.com/client-name"  = "terraform"
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].metadata[0].annotations["client.knative.dev/user-image"],
      template[0].metadata[0].annotations["run.googleapis.com/client-name"],
      template[0].metadata[0].annotations["run.googleapis.com/client-version"],
      template[0].metadata[0].annotations["run.googleapis.com/sandbox"],
      metadata[0].annotations["serving.knative.dev/creator"],
      metadata[0].annotations["serving.knative.dev/lastModifier"],
      metadata[0].annotations["run.googleapis.com/ingress-status"],
      metadata[0].annotations["run.googleapis.com/launch-stage"],
      metadata[0].labels["cloud.googleapis.com/location"],
    ]
  }

  template {
    metadata {
      annotations = {
        # see https://github.com/hashicorp/terraform-provider-google/issues/6294
        "run.googleapis.com/vpc-access-egress"    = "private-ranges-only"
        "run.googleapis.com/vpc-access-connector" = "projects/${data.google_project.project.project_id}/locations/${var.google_region}/connectors/api"
        "run.googleapis.com/cpu-throttling"       = true
        "autoscaling.knative.dev/maxScale"        = 30
        "autoscaling.knative.dev/minScale"        = 1
      }
    }
    spec {
      timeout_seconds = 60

      service_account_name = google_service_account.proxy_sa.email

      containers {
        image = var.proxy_image_name

        resources {
          limits = {
            "cpu"    = "1.0",
            "memory" = "512Mi"
          }
        }

        ports {
          container_port = 15551
        }

        env {
          name  = "PROJECT_NAME"
          value = data.google_project.project.name
        }
        env {
          name  = "REGISTRY_URL"
          value = var.registry_internal_base_url
        }
        env {
          name  = "PUBLIC_BASE_URL"
          value = var.registry_public_base_url
        }
        env {
          name = "DATABASE_URL"
          value_from {
            secret_key_ref {
              name = "psql_uri"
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
              name = "psql_server_ssl_cert"
              key  = "latest"
            }
          }
        }
        env {
          name = "DATABASE_SSL_CLIENT_CERT_FILE"
          value_from {
            secret_key_ref {
              name = "psql_client_ssl_cert"
              key  = "latest"
            }
          }
        }

        env {
          name = "GCP_ACCESS_TOKEN"

          value_from {
            secret_key_ref {
              name = "proxy_gcp_access_token_version"
              key  = "latest"
            }
          }
        }

        env {
          name = "DATABASE_SSL_CLIENT_KEY_FILE"
          value_from {
            secret_key_ref {
              name = "psql_client_ssl_key"
              key  = "latest"
            }
          }
        }
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }
}

resource "google_compute_region_network_endpoint_group" "proxy_service" {
  depends_on = [
    google_cloud_run_service.proxy_service
  ]
  name                  = "reliably-proxy-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.google_region
  cloud_run {
    service = google_cloud_run_service.proxy_service.name
  }
}

data "google_iam_policy" "pypi_noauth" {
  binding {
    role    = "roles/run.invoker"
    members = ["allUsers"]
  }
}

resource "google_cloud_run_service_iam_policy" "pypi_noauth" {
  depends_on = [
    google_cloud_run_service.proxy_service
  ]
  location = google_cloud_run_service.proxy_service.location
  project  = google_cloud_run_service.proxy_service.project
  service  = google_cloud_run_service.proxy_service.name

  policy_data = data.google_iam_policy.noauth.policy_data
}


resource "google_monitoring_service" "proxy" {
  depends_on = [
    google_cloud_run_service.proxy_service
  ]
  service_id   = "proxy-service"
  project      = data.google_project.project.number
  display_name = "Pypi proxy service"

  basic_service {
    service_type = "CLOUD_RUN"
    service_labels = {
      location : var.google_region
      service_name : google_cloud_run_service.proxy_service.name
    }
  }
}

resource "google_monitoring_slo" "proxy_availability" {
  project      = data.google_project.project.number
  service      = google_monitoring_service.proxy.service_id
  display_name = "95% - Availability - Calendar week"

  goal            = 0.95
  calendar_period = "WEEK"

  basic_sli {
    availability {
    }
  }
}

resource "google_monitoring_slo" "proxy_latency" {
  project      = data.google_project.project.number
  service      = google_monitoring_service.proxy.service_id
  display_name = "95% - Latency - Calendar week"

  goal            = 0.95
  calendar_period = "WEEK"

  basic_sli {
    latency {
      threshold = "0.25s"
    }
  }
}
