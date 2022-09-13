terraform {

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 3.66"
    }

    google-beta = {
      source  = "hashicorp/google"
      version = "~> 3.66"
    }

    postgresql = {
      source = "cyrilgdn/postgresql"
      version = "1.15.0"
    }
  }

  backend "gcs" {}
}
