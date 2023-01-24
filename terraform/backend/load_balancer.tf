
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
      security_policy         = google_compute_security_policy.cloud-armor-security-policy[0].id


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
      compression_mode        = "AUTOMATIC"
      custom_request_headers  = null
      custom_response_headers = null
      security_policy         = google_compute_security_policy.cloud-armor-security-policy[0].id

      health_check = {
        check_interval_sec = 10
        timeout_sec        = 2
        request_path       = "/health"
        port               = 15550
        logging            = true
      }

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

resource "google_compute_security_policy" "cloud-armor-security-policy" {
  count   = 1
  project = data.google_project.project.number
  name    = "cloud-armor-waf-policy"
  dynamic "rule" {
    for_each = var.default_rules
    content {
      action      = rule.value.action
      priority    = rule.value.priority
      description = rule.value.description
      match {
        versioned_expr = rule.value.versioned_expr
        config {
          src_ip_ranges = rule.value.src_ip_ranges
        }
      }
    }
  }
  dynamic "rule" {
    for_each = var.owasp_rules
    content {
      action   = rule.value.action
      priority = rule.value.priority
      match {
        expr {
          expression = rule.value.expression
        }
      }
    }
  }
}

resource "google_compute_security_policy" "api-throttling" {
  name     = "api-throttle"
  provider = google-beta

  rule {
    action   = "throttle"
    preview  = true
    priority = "902"
    rate_limit_options {
      conform_action      = "allow"
      exceed_action       = "deny(429)"
      enforce_on_key      = "HTTP_HEADER"
      enforce_on_key_name = "Authorization"
      rate_limit_threshold {
        count        = "30"
        interval_sec = "60"
      }
    }
    match {
      match {
        expr {
          expression = "request.path.lower().matches('/api/v1/*$')"
        }
      }
    }
  }
}

resource "google_compute_security_policy" "session-throttling" {
  name     = "session-throttle"
  provider = google-beta

  rule {
    action   = "throttle"
    preview  = true
    priority = "901"
    rate_limit_options {
      conform_action      = "allow"
      exceed_action       = "deny(429)"
      enforce_on_key      = "HTTP_COOKIE"
      enforce_on_key_name = "session"
      rate_limit_threshold {
        count        = "30"
        interval_sec = "60"
      }
    }
    match {
      match {
        expr {
          expression = "!request.path.lower().matches('/api/v1/*$')"
        }
      }
    }
  }
}

resource "google_compute_security_policy" "login-throttling" {
  name     = "login-throttle"
  provider = google-beta

  rule {
    action   = "throttle"
    preview  = true
    priority = "900"
    rate_limit_options {
      conform_action = "allow"
      exceed_action  = "deny(429)"
      enforce_on_key = "IP"
      rate_limit_threshold {
        count        = "10"
        interval_sec = "60"
      }
    }
    match {
      match {
        expr {
          expression = "request.path.lower().matches('/login/*$')"
        }
      }
    }
  }
}
