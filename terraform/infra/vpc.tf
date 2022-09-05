module "vpc" {
    source  = "terraform-google-modules/network/google"
    version = "~> 4.0"

    project_id   = google_project.project.project_id
    network_name = "${google_project.project.project_id}-vpc"
    routing_mode = "GLOBAL"

    depends_on = [google_project_service.service]

    subnets = [
        {
            subnet_name           = "${google_project.project.project_id}-subnet"
            subnet_ip             = "10.10.10.0/24"
            subnet_region         = var.google_region
        }
    ]
}

resource "google_vpc_access_connector" "connector" {
  project       = google_project.project.project_id
  name          = "api"
  region        = var.google_region
  ip_cidr_range = "10.8.0.0/28"
  network       = module.vpc.network_name
}

resource "google_compute_global_address" "private_ip_address" {
  project       = google_project.project.project_id
  name          = "private-ip-address"
  purpose       = "VPC_PEERING"
  address_type  = "INTERNAL"
  prefix_length = 16
  network       = module.vpc.network_id
}

resource "google_service_networking_connection" "private_vpc_connection" {
  network                 = module.vpc.network_id
  service                 = "servicenetworking.googleapis.com"
  reserved_peering_ranges = [google_compute_global_address.private_ip_address.name]
}