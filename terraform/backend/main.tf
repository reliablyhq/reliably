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
  project = var.google_project
  region  = var.google_region
}

provider "google-beta" {
  project = var.google_project
  region  = var.google_region
}

data "google_project" "project" {

  project_id = var.google_project

}
