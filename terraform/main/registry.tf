resource "google_artifact_registry_repository" "eu-reliably" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "europe"
  repository_id = "eu-reliably"
  description   = "Reliably container repository in Europe"
  format        = "DOCKER"

  docker_config {
    immutable_tags = false
  }
}

resource "google_artifact_registry_repository" "eu-chaostoolkit" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "europe"
  repository_id = "eu-chaostoolkit"
  description   = "Chaos Toolkit container repository in Europe"
  format        = "DOCKER"

  docker_config {
    immutable_tags = true
  }
}

resource "google_artifact_registry_repository" "us-reliably" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "us"
  repository_id = "us-reliably"
  description   = "Reliably container repository in North America"
  format        = "DOCKER"

  docker_config {
    immutable_tags = false
  }
}

resource "google_artifact_registry_repository" "us-chaostoolkit" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "us"
  repository_id = "us-chaostoolkit"
  description   = "Chaos Toolkit container repository in North America"
  format        = "DOCKER"

  docker_config {
    immutable_tags = true
  }
}

resource "google_artifact_registry_repository" "eu-reliably-pypi" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "europe"
  repository_id = "reliably-pypi"
  description   = "Python packages for our customers in Europe"
  format        = "PYTHON"
  mode          = "STANDARD_REPOSITORY"
}

resource "google_artifact_registry_repository" "virtual-eu-pypi" {
  depends_on = [
    google_artifact_registry_repository.eu-reliably-pypi
  ]
  location      = "europe"
  repository_id = "pypi"
  description   = "Python packages delivered from Europe"
  format        = "python"
  mode          = "VIRTUAL_REPOSITORY"
  virtual_repository_config {
    upstream_policies {
      id         = "reliably-pypi"
      repository = google_artifact_registry_repository.eu-reliably-pypi.id
      priority   = 1
    }
  }
}

resource "google_artifact_registry_repository" "us-reliably-pypi" {
  provider = google-beta
  project  = google_project.project.project_id

  location      = "us"
  repository_id = "reliably-pypi"
  description   = "Python packages for our customers in North America"
  format        = "PYTHON"
  mode          = "STANDARD_REPOSITORY"
}

resource "google_artifact_registry_repository" "virtual-us-pypi" {
  depends_on = [
    google_artifact_registry_repository.us-reliably-pypi
  ]
  location      = "us"
  repository_id = "pypi"
  description   = "Python packages delivered from the US"
  format        = "python"
  mode          = "VIRTUAL_REPOSITORY"
  virtual_repository_config {
    upstream_policies {
      id         = "reliably-pypi"
      repository = google_artifact_registry_repository.us-reliably-pypi.id
      priority   = 1
    }
  }
}
