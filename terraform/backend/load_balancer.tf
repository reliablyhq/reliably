resource "google_compute_global_address" "public_ip_address" {
  project      = google_project.project.project_id
  name         = "reliably-lb-global-public-address"
  ip_version   = "IPV4"
  address_type = "EXTERNAL"
}


module "lb-http" {
  source  = "GoogleCloudPlatform/lb-http/google//modules/serverless_negs"
  version = "~> 6.3"

  project = data.google_project.project.number
  name    = "main-lb"
  url_map = google_compute_url_map.default.id
  address = google_compute_global_address.public_ip_address.address

  ssl        = true
  ssl_policy = google_compute_ssl_policy.ssl_policy.name

  managed_ssl_certificate_domains = [var.domain]
  https_redirect                  = true
  backends = {
    default = {
      description             = null
      enable_cdn              = false
      custom_request_headers  = null
      custom_response_headers = null
      security_policy         = null


      log_config = {
        enable      = true
        sample_rate = 1.0
      }

      groups = [
        {
          group = google_compute_region_network_endpoint_group.backend_service.id
        },
        {
          group = google_compute_region_network_endpoint_group.frontend_service.id
        }
      ]

      iap_config = {
        enable               = false
        oauth2_client_id     = null
        oauth2_client_secret = null
      }
    }
  }
}

resource "google_compute_url_map" "default" {
  project         = data.google_project.project.number
  name            = "main-lb"
  default_service = google_compute_backend_service.frontend_service.id


  host_rule {
    hosts        = [var.domain]
    path_matcher = "allpaths"
  }

  path_matcher {
    name            = "allpaths"
    default_service = google_compute_backend_service.frontend_service.id

    path_rule {
      paths   = ["/api", "/api/*"]
      service = google_cloud_run_google_compute_backend_serviceservice.backend_service.id
    }

    path_rule {
      paths   = ["/login", "/login/**", "/logout"]
      service = google_compute_backend_service.backend_service.id
    }

    path_rule {
      paths   = ["/me", "/me/**"]
      service = google_compute_backend_service.backend_service.id
    }

    path_rule {
      paths   = ["/organization", "/organization/**"]
      service = google_compute_backend_service.backend_service.id
    }

    path_rule {
      paths   = ["/*"]
      service = google_compute_backend_service.frontend_service.id
    }
  }
}


resource "google_compute_ssl_policy" "ssl_policy" {
  project = data.google_project.project.number
  name    = "ssl-policy"
  profile = "MODERN"
}
