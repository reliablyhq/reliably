resource "google_artifact_registry_repository" "reliably" {
  location      = "europe"
  repository_id = "reliably"
  description   = "Reliably container repository"
  format        = "DOCKER"
}

resource "google_artifact_registry_repository" "chaostoolkit" {
  location      = "europe-west1"
  repository_id = "chaostoolkit"
  description   = "Chaos Toolkit container repository"
  format        = "DOCKER"
}
