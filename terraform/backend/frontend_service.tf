resource "random_password" "frontend_sa_suffix" {
  length  = 8
  special = false
  upper   = false

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}

resource "google_service_account" "frontend_sa" {
  project      = data.google_project.project.number
  account_id   = "frontend-service-${random_password.frontend_sa_suffix.result}"
  display_name = "Frontend service Cloud Run"
}

resource "google_project_iam_member" "frontend_sa" {
  for_each = toset([
    "roles/storage.objectViewer",
  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.frontend_sa.email}"
  project = data.google_project.project.number
}

# sad https://github.com/hashicorp/terraform/issues/17726#issuecomment-377357866
resource "null_resource" "before-frontend-sa" {}

resource "null_resource" "delay-frontend-sa" {
  provisioner "local-exec" {
    command = "sleep 10"
  }
  triggers = {
    "before" = "${null_resource.before-frontend-sa.id}"
  }
}

resource "google_cloud_run_service" "frontend_service" {
  provider                   = google-beta
  name                       = "reliably-frontend"
  location                   = var.google_region
  autogenerate_revision_name = true

  depends_on = [
    null_resource.delay-frontend-sa,
    google_project_iam_member.frontend_sa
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
        "run.googleapis.com/startup-cpu-boost"    = true
        "autoscaling.knative.dev/maxScale"        = 30
        "autoscaling.knative.dev/minScale"        = 0
      }
    }
    spec {
      timeout_seconds = 60

      service_account_name = google_service_account.frontend_sa.email

      containers {
        image = var.frontend_image_name
        resources {
          limits = {
            "cpu"    = "1.0",
            "memory" = "256Mi"
          }
        }

        ports {
          container_port = 8080
        }
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }
}

resource "google_compute_region_network_endpoint_group" "frontend_service" {
  name                  = "reliably-frontend-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.google_region
  cloud_run {
    service = google_cloud_run_service.frontend_service.name
  }
}



data "google_iam_policy" "noauth_frontend" {
  binding {
    role    = "roles/run.invoker"
    members = ["allUsers"]
  }
}

resource "google_cloud_run_service_iam_policy" "noauth_frontend" {
  location = google_cloud_run_service.frontend_service.location
  project  = google_cloud_run_service.frontend_service.project
  service  = google_cloud_run_service.frontend_service.name

  policy_data = data.google_iam_policy.noauth_frontend.policy_data
}
