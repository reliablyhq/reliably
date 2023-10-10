
resource "random_password" "lbsuffix" {
  length  = 8
  special = false
  upper   = false

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}


module "lb-http" {
  source  = "GoogleCloudPlatform/lb-http/google//modules/serverless_negs"
  version = "~> 9.0"

  project        = data.google_project.project.number
  name           = "main-lb-${random_password.lbsuffix.result}"
  url_map        = google_compute_url_map.default.id
  create_url_map = false

  ssl                             = true
  ssl_policy                      = google_compute_ssl_policy.ssl_policy.id
  managed_ssl_certificate_domains = [var.domain, var.proxy_domain, var.ctk_releases_checker_domain, var.chaosiq_domain]
  random_certificate_suffix       = true
  use_ssl_certificates            = false
  https_redirect                  = true
  load_balancing_scheme           = "EXTERNAL_MANAGED"

  backends = {
    default = {
      description             = "Frontend service"
      enable_cdn              = true
      port_name               = null
      protocol                = "HTTP"
      compression_mode        = "AUTOMATIC"
      custom_request_headers  = null
      custom_response_headers = null
      edge_security_policy    = null
      session_affinity        = "HTTP_COOKIE"
      security_policy         = google_compute_security_policy.cloud-armor-security-policy[0].id

      cdn_policy = {
        cache_mode  = "CACHE_ALL_STATIC"
        default_ttl = 3600
        client_ttl  = 7200
        max_ttl     = 10800
        cache_key_policy = {
          include_host          = true
          include_protocol      = true
          include_query_string  = true
          include_named_cookies = ["__next_preview_data", "__prerender_bypass"]
        }
      }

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
      port_name               = null
      protocol                = "HTTP"
      compression_mode        = "DISABLED"
      custom_request_headers  = null
      custom_response_headers = null
      edge_security_policy    = null

      security_policy = google_compute_security_policy.cloud-armor-security-policy[0].id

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

    pypi-proxy = {
      description             = "Pypi Proxy service"
      enable_cdn              = false
      port_name               = null
      protocol                = "HTTP"
      compression_mode        = "DISABLED"
      custom_request_headers  = null
      custom_response_headers = null
      edge_security_policy    = null
      security_policy         = google_compute_security_policy.cloud-armor-security-policy[0].id

      health_check = {
        check_interval_sec = 10
        timeout_sec        = 2
        request_path       = "/health"
        port               = 15551
        logging            = true
      }

      log_config = {
        enable      = true
        sample_rate = 1.0
      }

      groups = [
        {
          group = google_compute_region_network_endpoint_group.proxy_service.id
        }
      ]

      iap_config = {
        enable               = false
        oauth2_client_id     = null
        oauth2_client_secret = null
      }
    }

    ctk-release-checker = {
      description             = "Chaos Toolkit Release Checker"
      enable_cdn              = false
      port_name               = null
      protocol                = "HTTP"
      compression_mode        = "DISABLED"
      custom_request_headers  = null
      custom_response_headers = null
      edge_security_policy    = null
      security_policy         = google_compute_security_policy.cloud-armor-security-policy[0].id

      log_config = {
        enable      = true
        sample_rate = 1.0
      }

      groups = [
        {
          group = google_compute_region_network_endpoint_group.ctk_release_service.id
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

  host_rule {
    hosts        = [var.proxy_domain]
    path_matcher = "proxypaths"
  }

  host_rule {
    hosts        = [var.ctk_releases_checker_domain]
    path_matcher = "ctkreleasepaths"
  }

  host_rule {
    hosts        = [var.chaosiq_domain]
    path_matcher = "chaosiqiopaths"
  }

  path_matcher {
    name = "chaosiqiopaths"
    default_url_redirect {
      host_redirect          = "reliably.com"
      https_redirect         = false
      path_redirect          = "/"
      redirect_response_code = "PERMANENT_REDIRECT"
      strip_query            = true
    }
  }

  path_matcher {
    name            = "proxypaths"
    default_service = module.lb-http.backend_services["pypi-proxy"].self_link

    path_rule {
      paths   = ["/pypi", "/pypi/*"]
      service = module.lb-http.backend_services["pypi-proxy"].self_link

    }
  }

  path_matcher {
    name            = "ctkreleasepaths"
    default_service = module.lb-http.backend_services["ctk-release-checker"].self_link

    path_rule {
      paths   = ["/latest"]
      service = module.lb-http.backend_services["ctk-release-checker"].self_link

    }
  }

  path_matcher {
    name            = "allpaths"
    default_service = module.lb-http.backend_services["default"].self_link

    path_rule {
      paths   = ["/api", "/api/*"]
      service = module.lb-http.backend_services["backend"].self_link

    }

    path_rule {
      paths   = ["/webhooks/*"]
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
  project         = data.google_project.project.number
  name            = "ssl-policy"
  profile         = "MODERN"
  min_tls_version = "TLS_1_2"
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
  rule {
    action   = "throttle"
    preview  = false
    priority = "902"
    rate_limit_options {
      conform_action      = "allow"
      exceed_action       = "deny(429)"
      enforce_on_key      = "HTTP_HEADER"
      enforce_on_key_name = "Authorization"
      rate_limit_threshold {
        count        = "300"
        interval_sec = "60"
      }
    }
    match {
      expr {
        expression = "request.path.lower().matches('/api/v1/*$')"
      }
    }
  }
  rule {
    action   = "throttle"
    preview  = false
    priority = "901"
    rate_limit_options {
      conform_action      = "allow"
      exceed_action       = "deny(429)"
      enforce_on_key      = "HTTP_COOKIE"
      enforce_on_key_name = "session"
      rate_limit_threshold {
        count        = "240"
        interval_sec = "60"
      }
    }
    match {
      expr {
        expression = "!request.path.lower().matches('/api/v1/*$')"
      }
    }
  }
  rule {
    action   = "throttle"
    preview  = false
    priority = "900"
    rate_limit_options {
      conform_action = "allow"
      exceed_action  = "deny(429)"
      enforce_on_key = "IP"
      rate_limit_threshold {
        count        = "120"
        interval_sec = "60"
      }
    }
    match {
      expr {
        expression = "request.path.lower().matches('/login/*$')"
      }
    }
  }
}
