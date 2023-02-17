terraform {

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 4.36"
    }

    google-beta = {
      source  = "hashicorp/google-beta"
      version = "~> 4.36"
    }
  }

  backend "gcs" {}
}

provider "google" {
  region = var.google_region
}

provider "google-beta" {
  region = var.google_region
}
