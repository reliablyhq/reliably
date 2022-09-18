
module "lb-http" {
  source  = "GoogleCloudPlatform/lb-http/google//modules/serverless_negs"
  version = "~> 6.3"

  project        = data.google_project.project.number
  name           = "main-lb"
  url_map        = google_compute_url_map.default.id
  create_url_map = false

  ssl                             = true
  ssl_policy                      = google_compute_ssl_policy.ssl_policy.id
  managed_ssl_certificate_domains = [var.domain]
  https_redirect                  = true

  backends = {
    default = {
      description             = "Frontend service"
      enable_cdn              = true
      custom_request_headers  = null
      custom_response_headers = null
      security_policy         = null


      log_config = {
        enable      = true
        sample_rate = 1.0
      }

      groups = [
        {
          group = google_compute_region_network_endpoint_group.frontend_service.id
        }
      ]

      iap_config = {
        enable               = false
        oauth2_client_id     = null
        oauth2_client_secret = null
      }
    },

    backend = {
      description             = "Backend service"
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
  name            = "main-urlmap"
  default_service = module.lb-http.backend_services["default"].self_link


  host_rule {
    hosts        = [var.domain]
    path_matcher = "allpaths"
  }

  path_matcher {
    name            = "allpaths"
    default_service = module.lb-http.backend_services["default"].self_link

    path_rule {
      paths   = ["/api/v1", "/api/v1/*"]
      service = module.lb-http.backend_services["backend"].self_link
      match_rules {
        prefix_match = "/api/v1"
        ignore_case  = true
        header_matches {
          header_name = "authorization"
        }
      }
    }

    path_rule {
      paths   = ["/api", "/api/*"]
      service = module.lb-http.backend_services["backend"].self_link

    }

    path_rule {
      paths   = ["/login", "/login/"]
      service = module.lb-http.backend_services["default"].self_link
    }

    path_rule {
      paths   = ["/login/*", "/logout"]
      service = module.lb-http.backend_services["backend"].self_link
    }

    path_rule {
      paths   = ["/", "/*"]
      service = module.lb-http.backend_services["default"].self_link
    }
  }
}


resource "google_compute_ssl_policy" "ssl_policy" {
  project = data.google_project.project.number
  name    = "ssl-policy"
  profile = "MODERN"
}
