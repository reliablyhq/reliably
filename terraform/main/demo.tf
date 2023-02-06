resource "google_sql_database_instance" "demo-db" {
  depends_on = [
    google_sql_database.db,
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
      private_network = module.vpc.network_id
    }

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = true
      binary_log_enabled             = true
      start_time                     = "09:00"
    }
  }
  deletion_protection = false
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
  deletion_protection = false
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
  project     = google_project.project.project_id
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
  secret_id = "demo_db_user_name"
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
