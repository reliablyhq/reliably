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


###############################################################################

module "demo-vpc" {
  source  = "terraform-google-modules/network/google"
  version = "~> 6.0"

  project_id   = var.google_project
  network_name = "${var.google_project}-demo-vpc"
  routing_mode = "GLOBAL"

  subnets = [
    {
      subnet_name   = "${var.google_project}-demo-subnet"
      subnet_ip     = "10.10.11.0/24"
      subnet_region = var.google_region
    }
  ]
}

resource "google_vpc_access_connector" "demo-connector" {
  project       = var.google_project
  name          = "demo"
  region        = var.google_region
  ip_cidr_range = "10.9.0.0/28"
  network       = module.demo-vpc.network_name
}

resource "google_compute_global_address" "demo-private_ip_address" {
  project       = var.google_project
  name          = "demo-private-ip-address"
  purpose       = "VPC_PEERING"
  address_type  = "INTERNAL"
  prefix_length = 16
  network       = module.demo-vpc.network_id
}

resource "google_service_networking_connection" "private_vpc_connection" {
  network                 = module.demo-vpc.network_id
  service                 = "servicenetworking.googleapis.com"
  reserved_peering_ranges = [google_compute_global_address.demo-private_ip_address.name]
}


###############################################################################



resource "google_sql_database_instance" "demo-db" {
  depends_on = [
    google_service_networking_connection.private_vpc_connection
  ]
  name             = "demo"
  region           = var.google_region
  database_version = "POSTGRES_14"
  settings {
    tier              = "db-g1-small"
    availability_type = "REGIONAL"

    location_preference {
      zone = "${var.google_region}-b"
    }

    ip_configuration {
      require_ssl     = true
      ipv4_enabled    = true
      private_network = module.demo-vpc.network_id
    }

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = true
      start_time                     = "09:00"
    }
  }
  deletion_protection = true
}

resource "google_sql_database" "demo" {
  name      = "demo"
  project   = var.google_project
  instance  = google_sql_database_instance.demo-db.name
  charset   = "UTF8"
  collation = "en_US.UTF8"
}


resource "google_sql_database_instance" "read_replica" {
  name                 = "demo-read-replica"
  master_instance_name = google_sql_database_instance.demo-db.name
  region               = var.google_region
  database_version     = "POSTGRES_14"

  replica_configuration {
    failover_target = false
  }

  settings {
    tier              = "db-g1-small"
    availability_type = "ZONAL"
    disk_size         = "100"
  }
  deletion_protection = true
}

resource "random_id" "demo-db-pwd" {
  byte_length = 8
}

resource "google_sql_user" "demo-db-user" {
  name     = "demo"
  instance = google_sql_database_instance.demo-db.name
  password = random_id.demo-db-pwd.hex
}


resource "google_sql_ssl_cert" "db_demo_client_cert" {
  project     = var.google_project
  common_name = "reliably_db_cert"
  instance    = google_sql_database_instance.demo-db.name
}

# store cert in secret
resource "google_secret_manager_secret" "db_demo_ca_cert" {
  secret_id = "psql_demo_server_ssl_cert"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_demo_client_cert" {
  secret_id = "psql_demo_client_ssl_cert"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_demo_client_key" {
  secret_id = "psql_demo_client_ssl_key"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_demo_connection_name" {
  secret_id = "psql_demo_connection_name"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_demo_ip" {
  secret_id = "psql_demo_ip"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_demo_username" {
  secret_id = "demo_db_username"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_demo_user_password" {
  secret_id = "demo_db_user_password"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}


resource "google_secret_manager_secret" "db_demo_uri" {
  secret_id = "psql_demo_uri"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "db_demo_ca_cert_version" {
  secret = google_secret_manager_secret.db_demo_ca_cert.id

  secret_data = google_sql_ssl_cert.db_demo_client_cert.server_ca_cert
}

resource "google_secret_manager_secret_version" "db_demo_client_cert_version" {
  secret = google_secret_manager_secret.db_demo_client_cert.id

  secret_data = google_sql_ssl_cert.db_demo_client_cert.cert
}

resource "google_secret_manager_secret_version" "db_demo_client_key_version" {
  secret = google_secret_manager_secret.db_demo_client_key.id

  secret_data = google_sql_ssl_cert.db_demo_client_cert.private_key
}

resource "google_secret_manager_secret_version" "db_demo_connection_name_version" {
  secret = google_secret_manager_secret.db_demo_connection_name.id

  secret_data = google_sql_database_instance.demo-db.connection_name
}

resource "google_secret_manager_secret_version" "db_demo_ip_version" {
  secret = google_secret_manager_secret.db_demo_ip.id

  secret_data = google_sql_database_instance.demo-db.private_ip_address
}

resource "google_secret_manager_secret_version" "db_demo_user_name_version" {
  secret = google_secret_manager_secret.db_demo_username.id

  secret_data = google_sql_user.demo-db-user.name
}

resource "google_secret_manager_secret_version" "db_demo_user_password_version" {
  secret = google_secret_manager_secret.db_demo_user_password.id

  secret_data = random_id.demo-db-pwd.hex
}

resource "google_secret_manager_secret_version" "db_demo_uri_version" {
  secret = google_secret_manager_secret.db_demo_uri.id

  secret_data = "postgresql+asyncpg://${google_secret_manager_secret_version.db_demo_user_name_version.secret_data}:${random_id.demo-db-pwd.hex}@${google_sql_database_instance.demo-db.private_ip_address}:5432/demo"
}


##############################################################################

resource "random_password" "demo-sa-suffix" {
  length  = 8
  special = false
  upper   = false

  // force recreating everytime
  keepers = {
    uuid = "${uuid()}"
  }
}

resource "google_service_account" "demo-sa" {
  project      = var.google_project
  account_id   = "demo-service-${random_password.demo-sa-suffix.result}"
  display_name = "Demo service Cloud Run"
}

resource "google_project_iam_member" "demo-sa" {
  for_each = toset([
    "roles/storage.objectViewer",
    "roles/run.developer",
    "roles/iam.serviceAccountUser",
    "roles/secretmanager.secretAccessor",
    "roles/cloudtrace.agent",
    "roles/cloudsql.client",

  ])
  role    = each.key
  member  = "serviceAccount:${google_service_account.demo-sa.email}"
  project = var.google_project
}

resource "google_kms_crypto_key_iam_member" "demo-kms" {
  depends_on = [
    google_project_iam_member.demo-sa
  ]
  role          = "roles/cloudkms.cryptoKeyEncrypterDecrypter"
  crypto_key_id = "global/verification/environment"

  member = "serviceAccount:${google_service_account.demo-sa.email}"
}


resource "google_cloud_run_service" "demo-service" {
  provider                   = google-beta
  name                       = "reliably-demo"
  location                   = var.google_region
  autogenerate_revision_name = true
  depends_on = [
    google_project_iam_member.demo-sa
  ]

  metadata {
    annotations = {
      "run.googleapis.com/launch-stage" = "BETA"
      "run.googleapis.com/ingress"      = "internal-and-cloud-load-balancing"
      "run.googleapis.com/client-name"  = "terraform"
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].metadata[0].annotations["client.knative.dev/user-image"],
      template[0].metadata[0].annotations["run.googleapis.com/client-name"],
      template[0].metadata[0].annotations["run.googleapis.com/client-version"],
      template[0].metadata[0].annotations["run.googleapis.com/sandbox"],
      metadata[0].annotations["serving.knative.dev/creator"],
      metadata[0].annotations["serving.knative.dev/lastModifier"],
      metadata[0].annotations["run.googleapis.com/ingress-status"],
      metadata[0].annotations["run.googleapis.com/launch-stage"],
      metadata[0].labels["cloud.googleapis.com/location"],
    ]
  }

  template {
    metadata {
      annotations = {
        "run.googleapis.com/vpc-access-egress"    = "private-ranges-only"
        "run.googleapis.com/vpc-access-connector" = "projects/${var.google_project}/locations/${var.google_region}/connectors/demo"
        "run.googleapis.com/cpu-throttling"       = true
        "autoscaling.knative.dev/maxScale"        = 30
        "autoscaling.knative.dev/minScale"        = 0
      }
    }
    spec {
      timeout_seconds = 60

      service_account_name = google_service_account.demo-sa.email

      containers {
        image = var.demo_image_name
        resources {
          limits = {
            "cpu"    = "1.0",
            "memory" = "512Mi"
          }
        }

        ports {
          container_port = 8000
        }

        env {
          name = "RELIABLY_DEMO_DB_CONNECTION_NAME"
          value_from {
            secret_key_ref {
              name = "psql_demo_connection_name"
              key  = "latest"
            }
          }
        }
        env {
          name = "RELIABLY_DEMO_DB_USER"
          value_from {
            secret_key_ref {
              name = "demo_db_username"
              key  = "latest"
            }
          }
        }
        env {
          name = "RELIABLY_DEMO_DB_PASSWORD"
          value_from {
            secret_key_ref {
              name = "demo_db_user_password"
              key  = "latest"
            }
          }
        }
        env {
          name  = "RELIABLY_DEMO_DB_NAME"
          value = "demo"
        }
      }
    }
  }

  traffic {
    percent         = 100
    latest_revision = true
  }
}

resource "google_compute_region_network_endpoint_group" "demo-service" {
  depends_on = [
    google_cloud_run_service.demo-service
  ]
  name                  = "reliably-demo-neg"
  network_endpoint_type = "SERVERLESS"
  region                = var.google_region
  cloud_run {
    service = google_cloud_run_service.demo-service.name
  }
}

data "google_iam_policy" "noauth" {
  binding {
    role    = "roles/run.invoker"
    members = ["allUsers"]
  }
}

resource "google_cloud_run_service_iam_policy" "noauth" {
  depends_on = [
    google_cloud_run_service.demo-service
  ]
  location = google_cloud_run_service.demo-service.location
  project  = google_cloud_run_service.demo-service.project
  service  = google_cloud_run_service.demo-service.name

  policy_data = data.google_iam_policy.noauth.policy_data
}

###############################################################################

resource "google_monitoring_service" "demo" {
  depends_on = [
    google_cloud_run_service.demo-service
  ]
  service_id   = "demo-service"
  project      = var.google_project
  display_name = "Demo service"

  basic_service {
    service_type = "CLOUD_RUN"
    service_labels = {
      location : var.google_region
      service_name : google_cloud_run_service.demo-service.name
    }
  }
}

resource "google_monitoring_slo" "demo-service-availability" {
  project      = var.google_project
  service      = google_monitoring_service.demo.service_id
  display_name = "95% - Availability - Calendar week"

  goal            = 0.95
  calendar_period = "WEEK"

  basic_sli {
    availability {
    }
  }
}

resource "google_monitoring_slo" "demo-latency" {
  project      = var.google_project
  service      = google_monitoring_service.demo.service_id
  display_name = "95% - Latency - Calendar week"

  goal            = 0.95
  calendar_period = "WEEK"

  basic_sli {
    latency {
      threshold = "0.25s"
    }
  }
}

###############################################################################


module "demo-lb" {
  source  = "GoogleCloudPlatform/lb-http/google//modules/serverless_negs"
  version = "~> 7.0"

  project        = var.google_project
  name           = "demo-lb"
  url_map        = google_compute_url_map.demo.id
  create_url_map = false

  ssl                             = true
  ssl_policy                      = google_compute_ssl_policy.ssl_policy.id
  managed_ssl_certificate_domains = ["demo.reliably.com"]
  https_redirect                  = true

  backends = {
    default = {
      description             = "Demo service"
      enable_cdn              = false
      port_name               = null
      protocol                = "HTTP"
      compression_mode        = "DISABLED"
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

resource "google_compute_url_map" "demo" {
  project         = var.google_project
  name            = "demo-urlmap"
  default_service = module.demo-http.backend_services["default"].self_link


  host_rule {
    hosts        = ["demo.reliably.com"]
    path_matcher = "allpaths"
  }

  path_matcher {
    name            = "allpaths"
    default_service = module.demo-http.backend_services["default"].self_link

    path_rule {
      paths   = ["/", "/*"]
      service = module.demo-http.backend_services["default"].self_link

    }
  }
}


resource "google_compute_ssl_policy" "ssl_policy" {
  project = var.google_project
  name    = "demo-ssl-policy"
  profile = "MODERN"
}

resource "google_compute_security_policy" "cloud-armor-security-policy" {
  count   = 1
  project = var.google_project
  name    = "demo-cloud-armor-waf-policy"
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
        expression = "request.path.lower().matches('/*$')"
      }
    }
  }
}
