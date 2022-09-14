################################################################################
# Create a Cloud SQL 2nd generation instance
################################################################################
resource "google_sql_database_instance" "db" {
  project          = google_project.project.project_id
  database_version = "POSTGRES_14"
  region           = var.google_region
  depends_on       = [google_service_networking_connection.private_vpc_connection]

  settings {
    tier              = var.db_tier
    availability_type = "REGIONAL"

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
    }

    backup_configuration {
      enabled    = true
      start_time = "07:00"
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

resource "google_secret_manager_secret_version" "db_ca_cert_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = google_sql_ssl_cert.client_cert.cert
}


################################################################################
# Create a Cloud SQL Users
################################################################################

# migration user secret
resource "google_secret_manager_secret" "migration_user" {
  secret_id = "migration_user"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "migration_user_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = "migration"
}

# migration user password secret
resource "google_secret_manager_secret" "migration_secret" {
  secret_id = "migration_secret"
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

resource "google_secret_manager_secret_version" "migration_secret_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = random_id.db_migration_password.hex
}


resource "google_sql_user" "migration_user" {
  instance = google_sql_database_instance.db.name
  name     = google_secret_manager_secret_version.migration_user_version.secret_data
  password = random_id.db_migration_password.hex
}

# app user secret
resource "google_secret_manager_secret" "app_user" {
  secret_id = "app_user"
  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "app_user_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = "app"
}

# app user password secret
resource "google_secret_manager_secret" "app_user_secret" {
  secret_id = "app_user_secret"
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

resource "google_secret_manager_secret_version" "app_user_secret_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = random_id.db_app_password.hex
}


resource "google_sql_user" "app_user" {
  instance = google_sql_database_instance.db.name
  name     = google_secret_manager_secret_version.app_user_version.secret_data
  password = random_id.db_app_password.hex
}


################################################################################
# Grant Previliges
################################################################################


provider "postgresql" {
  scheme   = "gcppostgres"
  host     = google_sql_database_instance.db.connection_name
  username = google_secret_manager_secret_version.migration_user_version.secret_data
  password = random_id.db_migration_password.hex
}

resource "postgresql_schema" "schema" {
  name  = "reliably"
}

# -- app user perms --
resource "postgresql_grant" "app_grant_privileges_on_db" {
  database    = var.database
  role        = google_secret_manager_secret_version.app_user_version.secret_data
  object_type = "database"
  objects     = []
  privileges  = ["CONNECT", "TEMPORARY"]
    depends_on = [
      google_secret_manager_secret_version.app_user_version,
  ]
}

resource "postgresql_grant" "app_grant_privileges_on_tables" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_secret_version.secret_data
  object_type = "table"
  schema = postgresql_schema.schema.name
  objects     = []
  privileges  = ["SELECT", "INSERT", "UPDATE", "TRUNCATE", "TRIGGER", "REFERENCES"]
    depends_on = [
      google_secret_manager_secret_version.app_user_version,
  ]
}

# -- migration perms --
resource "postgresql_grant" "migration_grant_privileges_on_db" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_secret_version.secret_data
  object_type = "database"
  objects     = []
  privileges  = ["CREATE", "CONNECT", "TEMPORARY"]
    depends_on = [
      google_secret_manager_secret_version.migration_secret_version,
  ]
}

resource "postgresql_grant" "migration_grant_privileges_on_functions" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_secret_version.secret_data
  object_type = "function"
  schema = postgresql_schema.schema.name
  objects     = []
  privileges  = ["EXECUTE"]
    depends_on = [
      google_secret_manager_secret_version.migration_secret_version,
  ]
}

resource "postgresql_grant" "migration_grant_privileges_on_sequence" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_secret_version.secret_data
  object_type = "sequence"
  schema = postgresql_schema.schema.name
  objects     = []
  privileges  = ["EXECUTE"]
    depends_on = [
      google_secret_manager_secret_version.migration_secret_version,
  ]
}

resource "postgresql_grant" "migration_grant_privileges_on_procedure" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_secret_version.secret_data
  object_type = "procedure"
  schema = postgresql_schema.schema.name
  objects     = []
  privileges  = ["EXECUTE"]
    depends_on = [
      google_secret_manager_secret_version.migration_secret_version,
  ]
}

resource "postgresql_grant" "migration_grant_privileges_on_tables" {
  database    = var.database
  role        = google_secret_manager_secret_version.migration_secret_version.secret_data
  object_type = "table"
  schema = postgresql_schema.schema.name
  objects     = []
  privileges  = ["SELECT", "INSERT", "DELETE", "UPDATE", "TRUNCATE", "TRIGGER", "REFERENCES"]
    depends_on = [
      google_secret_manager_secret_version.migration_secret_version,
  ]
}
  
