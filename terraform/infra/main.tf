terraform {
  required_version = "= 0.15.4"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 3.66"
    }

    google-beta = {
      source  = "hashicorp/google"
      version = "~> 3.66"
    }
  }

  backend "gcs" {
    bucket  = "reliably-tf-backends"
    prefix  = "${var.google_project}/state"
  }
}

provider "google" {
  project = var.google_project
  region  = var.google_region
}

provider "google-beta" {
  project = var.google_project
  region  = var.google_region
}