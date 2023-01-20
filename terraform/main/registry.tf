resource "google_artifact_registry_repository" "eu-reliably" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "europe"
  repository_id = "eu-reliably"
  description   = "Reliably container repository in Europe"
  format        = "DOCKER"
}

resource "google_artifact_registry_repository" "eu-chaostoolkit" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "europe"
  repository_id = "eu-chaostoolkit"
  description   = "Chaos Toolkit container repository in Europe"
  format        = "DOCKER"
}

resource "google_artifact_registry_repository" "us-reliably" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "us"
  repository_id = "us-reliably"
  description   = "Reliably container repository in North America"
  format        = "DOCKER"
}

resource "google_artifact_registry_repository" "us-chaostoolkit" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "us"
  repository_id = "us-chaostoolkit"
  description   = "Chaos Toolkit container repository in North America"
  format        = "DOCKER"
}
