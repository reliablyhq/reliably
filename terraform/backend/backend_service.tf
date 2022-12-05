data "google_secret_manager_secret_version" "db_connection_name" {
  secret = "psql_connection_name"
}

resource "google_secret_manager_secret" "stripe_api_key" {
  secret_id = "stripe_api_key"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "stripe_api_key_version" {
  secret = google_secret_manager_secret.stripe_api_key.id

  secret_data = var.stripe_api_key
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

resource "random_password" "reliably_job_sa_suffix" {
  length  = 8
  special = false
  upper   = false

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}

resource "google_service_account" "reliably_job_sa" {
  project      = data.google_project.project.number
  account_id   = "reliably-plan-${random_password.reliably_job_sa_suffix.result}"
  display_name = "Reliably plan cloud run jobs"
}


resource "google_project_iam_member" "reliably_job_sa" {
  for_each = toset([
    "roles/secretmanager.secretAccessor",
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.reliably_job_sa.email}"
  project = data.google_project.project.number
}

resource "random_password" "backend_sa_suffix" {
  length  = 8
  special = false
  upper   = false

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}

resource "random_password" "custom_secret_role_suffix" {
  length  = 6
  special = false
  upper   = false

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}

# ref https://cloud.google.com/secret-manager/docs/access-control
resource "google_project_iam_custom_role" "custom_secret_role" {
  role_id     = "reliably.customSecret_${random_password.custom_secret_role_suffix.result}"
  title       = "Reliably custom role for secret"
  description = "Reliably custom role for secret creation/deletion at the minimal capability"
  permissions = [
    "secretmanager.secrets.create", # create secret in reliably cloud plan
    "secretmanager.secrets.delete",
    "secretmanager.versions.add"
  ]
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

resource "google_service_account" "backend_sa" {
  project      = data.google_project.project.number
  account_id   = "backend-service-${random_password.backend_sa_suffix.result}"
  display_name = "Backend service Cloud Run"
}

resource "google_project_iam_member" "backend_sa" {
  depends_on = [
    google_project_iam_custom_role.custom_secret_role
  ]
  for_each = toset([
    "roles/storage.objectViewer",
    "roles/run.developer",
    "roles/iam.serviceAccountUser",
    "roles/secretmanager.secretAccessor",
    "roles/cloudscheduler.admin"
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.backend_sa.email}"
  project = data.google_project.project.number
}

resource "google_project_iam_binding" "backend_sa_secret_role" {
  depends_on = [
    google_project_iam_custom_role.custom_secret_role,
    google_project_iam_member.backend_sa
  ]
  role = google_project_iam_custom_role.custom_secret_role.name
  members = [
    "serviceAccount:${google_service_account.backend_sa.email}"
  ]
  project = data.google_project.project.number
}

# sad https://github.com/hashicorp/terraform/issues/17726#issuecomment-377357866
resource "null_resource" "before" {}

resource "null_resource" "delay" {
  provisioner "local-exec" {
    command = "sleep 10"
  }
  triggers = {
    "before" = "${null_resource.before.id}"
  }
}

resource "google_cloud_run_service" "backend_service" {
  provider                   = google-beta
  name                       = "reliably-backend"
  location                   = var.google_region
  autogenerate_revision_name = true
  depends_on = [
    null_resource.delay,
    google_project_iam_member.backend_sa,
    google_project_iam_member.plan_sched_sa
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
        "run.googleapis.com/cloudsql-instances"   = data.google_secret_manager_secret_version.db_connection_name.secret_data
        "run.googleapis.com/cpu-throttling"       = true
        "autoscaling.knative.dev/maxScale"        = 30
        "autoscaling.knative.dev/minScale"        = 0
      }
    }
    spec {
      timeout_seconds = 60

      service_account_name = google_service_account.backend_sa.email

      containers {
        image = var.backend_image_name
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
          name  = "TEAM_PLAN_PRICE_ID"
          value = var.team_plan_price_id
        }
        env {
          name  = "CLOUDRUN_JOB_SA"
          value = google_service_account.reliably_job_sa.email
        }
        env {
          name  = "PLAN_SCHEDULER_SA"
          value = google_service_account.plan_sched_sa.email
        }

        env {
          name = "STRIPE_API_KEY"

          value_from {
            secret_key_ref {
              name = "stripe_api_key"
              key  = "latest"
            }
          }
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
          name = "DATABASE_SSL_CLIENT_KEY_FILE"
          value_from {
            secret_key_ref {
              name = "psql_client_ssl_key"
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
              name = "otel_endpoint"
              key  = "latest"
            }
          }
        }
        env {
          name = "OTEL_EXPORTER_OTLP_HEADERS"
          value_from {
            secret_key_ref {
              name = "otel_api_key"
              key  = "latest"
            }
          }
        }
        env {
          name = "SESSION_SECRET_KEY"
          value_from {
            secret_key_ref {
              name = "session_key"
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
              name = "oauth_github_client_id"
              key  = "latest"
            }
          }
        }
        env {
          name = "OAUTH_GITHUB_CLIENT_SECRET"
          value_from {
            secret_key_ref {
              name = "oauth_github_client_secret"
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
  depends_on = [
    google_cloud_run_service.backend_service
  ]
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
  depends_on = [
    google_cloud_run_service.backend_service
  ]
  location = google_cloud_run_service.backend_service.location
  project  = google_cloud_run_service.backend_service.project
  service  = google_cloud_run_service.backend_service.name

  policy_data = data.google_iam_policy.noauth.policy_data
}


resource "google_monitoring_custom_service" "backend" {
  depends_on = [
    google_cloud_run_service.backend_service
  ]
  project      = data.google_project.project.number
  display_name = "Backend API service"

  telemetry {
    resource_name = google_cloud_run_service.backend_service.name
  }
}

resource "google_monitoring_slo" "backend_http_error_slo" {
  project      = data.google_project.project.number
  service      = google_monitoring_custom_service.backend.service_id
  display_name = "Backend service error rate"

  goal                = 0.95
  rolling_period_days = 7

  request_based_sli {
    good_total_ratio {
      total_service_filter = "metric.type=\"loadbalancing.googleapis.com/https/request_count\" resource.type=\"https_lb_rule\" resource.label.\"url_map_name\"=\"main-lb\""
      good_service_filter  = "metric.type=\"loadbalancing.googleapis.com/https/request_count\" resource.type=\"https_lb_rule\" resource.label.\"url_map_name\"=\"main-lb\" metric.label.\"response_code_class\"<=\"499\""
    }
  }
}
