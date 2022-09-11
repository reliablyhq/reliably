################################################################################
# Create a Cloud SQL 2nd generation instance
################################################################################
resource "google_sql_database_instance" "db" {
  project          = google_project.project.project_id
  database_version = "POSTGRES_14"
  region           = var.region
  depends_on       = [google_service_networking_connection.private_vpc_connection]

  settings {
    tier              = "db-g1-small"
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
      ipv4_enabled    = false
      private_network = module.vpc.network_id
    }

    backup_configuration {
      enabled    = true
      start_time = "07:00"
    }
  }
}


resource "google_secret_manager_secret" "db_ca_cert" {
  secret_id = "psql_server_ca_cert"

  labels = {
    label = "cloudsql psql CA Cert"
  }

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

  secret_data = google_sql_database_instance.db.server_ca_cert.0.cert
}


################################################################################
# Create a Cloud SQL Users
################################################################################

# dbadmin user secret
resource "google_secret_manager_secret" "dbadmin_user" {
  secret_id = "dbadmin_user"

  labels = {
    label = "cloudsql dbadmin user"
  }

  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "google_secret_manager_secret_version" "dbadmin_user_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = "dbadmin"
}

# dbadmin user password secret
resource "google_secret_manager_secret" "dbadmin_secret" {
  secret_id = "dbadmin_secret"

  labels = {
    label = "cloudsql dbadmin secret"
  }

  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "random_password" "dbadmin_password" {
  length           = 16
  special          = true
  override_special = "!#$%&*()-_=+[]{}<>:?"
}

resource "google_secret_manager_secret_version" "dbadmin_secret_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = random_password.dbadmin_password.result
}


resource "google_sql_user" "dbadmin_user" {
  instance = google_sql_database_instance.db.name
  name     = google_secret_manager_secret_version.dbadmin_user_version.secret_data
  password = google_secret_manager_secret_version.dbadmin_secret_version.secret_data
}

# app user secret
resource "google_secret_manager_secret" "app_user" {
  secret_id = "app_user"

  labels = {
    label = "cloudsql app user"
  }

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
  secret_id = "app_secret"

  labels = {
    label = "cloudsql app user secret"
  }

  replication {
    user_managed {
      replicas {
        location = var.google_region
      }
    }
  }
}

resource "random_password" "app_password" {
  length           = 16
  special          = true
  override_special = "!#$%&*()-_=+[]{}<>:?"
}

resource "google_secret_manager_secret_version" "app_user_secret_version" {
  secret = google_secret_manager_secret.db_ca_cert.id

  secret_data = random_password.app_password.result
}


resource "google_sql_user" "app_user" {
  instance = google_sql_database_instance.db.name
  name     = google_secret_manager_secret_version.app_user_version.secret_data
  password = google_secret_manager_secret_version.app_user_secret_version.secret_data
}


################################################################################
# Grant Previliges
################################################################################

resource "postgresql_grant" "dbadmin_grant_privileges_on_db" {
  # count       = length(var.jnr_eng_member_roles)
  #for_each    = toset( ["table", "sequence"] )
  database    = "finance"
  role        = var.jnr_eng_member_roles[count.index]
  schema      = "public"
  object_type = "table"
  objects     = []
  privileges  = ["SELECT"]

    depends_on = [
    google_sql_user.jnr_eng_member_roles,
  ]
}
