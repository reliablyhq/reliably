terraform {

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.49"
    }

    google-beta = {
      source  = "hashicorp/google-beta"
      version = "~> 4.49"
    }

    postgresql = {
      source  = "cyrilgdn/postgresql"
      version = "1.15.0"
    }
  }

  backend "gcs" {}
}
