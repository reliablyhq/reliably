################################################################################
# Create a Cloud SQL 2nd generation instance
################################################################################
resource "google_sql_database_instance" "db" {
  project          = google_project.project.project_id
  database_version = "POSTGRES_14"
  region           = var.google_region
  depends_on = [
    google_project.project,
    google_service_networking_connection.private_vpc_connection
  ]

  deletion_protection = true

  settings {
    tier                  = var.db_tier
    availability_type     = "REGIONAL"
    disk_autoresize       = true
    disk_autoresize_limit = 150
    disk_size             = 50

    location_preference {
      zone = "${var.google_region}-b"
    }

    maintenance_window {
      day          = 7
      hour         = 14
      update_track = "stable"
    }

    ip_configuration {
      require_ssl     = true
      ipv4_enabled    = true
      private_network = module.vpc.network_id

      authorized_networks = {
        name = "GitHub Runner"
        value = "${var.db_allow_ip}/32"
      }
    }

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = true
      start_time                     = "07:00"
    }

    insights_config {
      query_insights_enabled  = true
      record_application_tags = true
      record_client_address   = true
    }
  }
}

resource "google_sql_database" "db" {
  name      = var.database
  project   = google_project.project.project_id
  instance  = google_sql_database_instance.db.name
  charset   = "UTF8"
  collation = "en_US.UTF8"
}

# create ssl cert on db instance
resource "google_sql_ssl_cert" "client_cert" {
  project     = google_project.project.project_id
  common_name = "reliably_db_cert"
  instance    = google_sql_database_instance.db.name
}

# store cert in secret
resource "google_secret_manager_secret" "db_ca_cert" {
  secret_id = "psql_server_ssl_cert"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_client_cert" {
  secret_id = "psql_client_ssl_cert"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_client_key" {
  secret_id = "psql_client_ssl_key"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_connection_name" {
  secret_id = "psql_connection_name"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret" "db_ip" {
  secret_id = "psql_ip"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "db_ca_cert_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = google_sql_ssl_cert.client_cert.server_ca_cert
}

resource "google_secret_manager_secret_version" "db_client_cert_version" {
  secret = google_secret_manager_secret.db_client_cert.id

  secret_data = google_sql_ssl_cert.client_cert.cert
}

resource "google_secret_manager_secret_version" "db_client_key_version" {
  secret = google_secret_manager_secret.db_client_key.id

  secret_data = google_sql_ssl_cert.client_cert.private_key
}

resource "google_secret_manager_secret_version" "db_connection_name_version" {
  secret = google_secret_manager_secret.db_connection_name.id

  secret_data = google_sql_database_instance.db.connection_name
}

resource "google_secret_manager_secret_version" "db_ip_version" {
  secret = google_secret_manager_secret.db_ip.id

  secret_data = google_sql_database_instance.db.private_ip_address
}

################################################################################
# Create a Cloud SQL Users
################################################################################

# migration user secret
resource "google_secret_manager_secret" "migration_user_name" {
  secret_id = "migration_user_name"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "migration_user_name_version" {
  secret = google_secret_manager_secret.migration_user_name.id

  secret_data = "migration"
}

# migration user password secret
resource "google_secret_manager_secret" "migration_user_password" {
  secret_id = "migration_user_password"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "random_id" "db_migration_password" {
  byte_length = 8
}

resource "google_secret_manager_secret_version" "migration_user_password_version" {
  secret = google_secret_manager_secret.migration_user_password.id

  secret_data = random_id.db_migration_password.hex
}


resource "google_sql_user" "migration_user" {
  instance = google_sql_database_instance.db.name
  name     = google_secret_manager_secret_version.migration_user_name_version.secret_data
  password = random_id.db_migration_password.hex
}


resource "google_secret_manager_secret" "db_migration_uri" {
  secret_id = "psql_migration_uri"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "db_migration_uri_version" {
  secret = google_secret_manager_secret.db_migration_uri.id

  secret_data = "postgresql://${google_secret_manager_secret_version.migration_user_name_version.secret_data}:${random_id.db_migration_password.hex}@${google_sql_database_instance.db.private_ip_address}:5432/${var.database}"
}


# app user secret
resource "google_secret_manager_secret" "app_user_name" {
  secret_id = "app_user_name"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "app_user_name_version" {
  secret = google_secret_manager_secret.app_user_name.id

  secret_data = "app"
}

# app user password secret
resource "google_secret_manager_secret" "app_user_password" {
  secret_id = "app_user_password"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "random_id" "db_app_password" {
  byte_length = 8
}

resource "google_secret_manager_secret_version" "app_user_password_version" {
  secret = google_secret_manager_secret.app_user_password.id

  secret_data = random_id.db_app_password.hex
}


resource "google_sql_user" "app_user" {
  instance = google_sql_database_instance.db.name
  name     = google_secret_manager_secret_version.app_user_name_version.secret_data
  password = random_id.db_app_password.hex
}


resource "google_secret_manager_secret" "db_uri" {
  secret_id = "psql_uri"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "db_uri_version" {
  secret = google_secret_manager_secret.db_uri.id

  secret_data = "postgresql+asyncpg://${google_secret_manager_secret_version.app_user_name_version.secret_data}:${random_id.db_app_password.hex}@${google_sql_database_instance.db.private_ip_address}:5432/${var.database}"
}


################################################################################
# Grant Previliges
################################################################################


provider "postgresql" {
  scheme   = "gcppostgres"
  host     = google_sql_database_instance.db.connection_name
  username = google_secret_manager_secret_version.migration_user_name_version.secret_data
  password = random_id.db_migration_password.hex
}

# -- app user perms --
resource "postgresql_grant" "app_grant_privileges_on_db" {
  database    = var.database
  role        = google_secret_manager_secret_version.app_user_name_version.secret_data
  object_type = "database"
  objects     = []
  privileges  = ["CONNECT", "TEMPORARY"]
  depends_on = [
    google_secret_manager_secret_version.app_user_name_version,
  ]
}

resource "postgresql_grant" "app_grant_privileges_on_tables" {
  database    = var.database
  role        = google_secret_manager_secret_version.app_user_name_version.secret_data
  object_type = "table"
  schema      = "public"
  objects     = []
  privileges  = ["ALL"]
  depends_on = [
    google_secret_manager_secret_version.app_user_name_version,
  ]
}

# -- migration perms --
resource "postgresql_grant" "migration_grant_privileges_on_db" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_user_name_version.secret_data
  object_type = "database"
  objects     = []
  privileges  = ["CREATE", "CONNECT", "TEMPORARY"]
  depends_on = [
    google_secret_manager_secret_version.migration_user_name_version,
  ]
}

resource "postgresql_grant" "migration_grant_privileges_on_functions" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_user_name_version.secret_data
  object_type = "function"
  schema      = "public"
  objects     = []
  privileges  = ["EXECUTE"]
  depends_on = [
    google_secret_manager_secret_version.migration_user_name_version,
  ]
}

resource "postgresql_grant" "migration_grant_privileges_on_sequence" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_user_name_version.secret_data
  object_type = "sequence"
  schema      = "public"
  objects     = []
  privileges  = ["ALL"]
  depends_on = [
    google_secret_manager_secret_version.migration_user_name_version,
  ]
}

resource "postgresql_grant" "migration_grant_privileges_on_procedure" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_user_name_version.secret_data
  object_type = "procedure"
  schema      = "public"
  objects     = []
  privileges  = ["EXECUTE"]
  depends_on = [
    google_secret_manager_secret_version.migration_user_name_version,
  ]
}

resource "postgresql_grant" "migration_grant_privileges_on_tables" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_user_name_version.secret_data
  object_type = "table"
  schema      = "public"
  objects     = []
  privileges  = ["SELECT", "INSERT", "DELETE", "UPDATE", "TRUNCATE", "TRIGGER", "REFERENCES"]
  depends_on = [
    google_secret_manager_secret_version.migration_user_name_version,
  ]
}
