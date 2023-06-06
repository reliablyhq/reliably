# Reliably Application server

Welcome to Reliably. This is the application server which serves the reliably
API used by Reliably services.

## Requirements

This application requires the following to run:

* A modern Linux distribution with systemd
* Python 3.11
* Access to a PostgreSQL 14+ database

### Modern Linux distribution with systemd

Reliably runs on Linux and expects systemd to support the following functions:

* Use systemd to supervise the `reliably-server` process
* Use systemd to run plans periodically

### Python 3.11

Reliably requires a recent version of Python to operate. Please make sure
you run Python 3.11 or superior.

### Access to a PostgreSQL 14+ database

Reliably only works with a PostgreSQL database and expects a recent version
(at least version 14).

The `reliably-server` process expects a non-admin user but with the following
privileges:

* `"CONNECT"`, `"TEMPORARY"` on the database
* `"ALL"` on the `public.table`

In addition, to run the migration script that populates and keep the schema
up to date, you need one user with the following privileges:

* `"CREATE"`, `"CONNECT"`, `"TEMPORARY"` on the database
* `"EXECUTE"` on the `function.table`
* `"EXECUTE"` on the `procedure.table`
* `"ALL"` on the `public.sequence`
* `"SELECT"`, `"INSERT"`, `"DELETE"`, `"UPDATE"`, `"TRUNCATE"`, `"TRIGGER"`, `"REFERENCES"` on the `public.table`

We suggest you create two distinct users.

## Getting Started

### Populating the database

The first task is to ensure your database is properly populated. Once done,
this should be seldom required, only reliably informs you the schema has been
changed.

To populate the database, create an `.env` file containing the following
information:

```
DATABASE_URL="postgresql://<USER>:<PASSWORD>@<SERVER_URL>:5432/reliably"
```

This the url of the the PosgtreSQL server with the user and password you created
specifically for the migration procedure.

Then, run following command, in the same directory where you have created
this `.env` file.

```
$ reliably-server migrate
```

### Running the server

You can run the `reliably-server` process manually or via systemd. We will
focus on first running it manually and explain the systemd supervision in a
following section.

#### Create the .env file for the server

Reliably requires a few settings to be made available via a simple set
of environment variables, usually grouped into a `.env` file.

Here is the template for that file:

```
# Global flags that you are running your own instance
ON_PREMISE="true"

## set a name for a default organization to be created when the server will
## be started the first time. It will also be the default organization
## where new users are added to.
ON_PREMISE_ORGANIZATIONS="<your org name>"

## set the domain your are serving the application under
HOSTNAME="0.0.0.0:8090"

DEPLOYMENT_STRATEGY="local"
ENVIRONMENT_STORE_STRATEGY="local"
ENABLE_STATIC_SERVING="true"
STATIC_DIRECTORY="<path to static files>"

FEATURE_LOGIN_EMAIL="true"
FEATURE_CONTAINER_DEPLOYMENT="true"
FEATURE_CLOUD_DEPLOYMENT="false"


# Log config
ACCESS_LOG_STDOUT="true"
APPLICATION_LOG_STDOUT="true"

## This can "INFO", "DEBUG", "ERROR", "WARNING"
LOG_LEVEL="INFO"


# Database config
DATABASE_URL="postgresql://<USER>:<PASSWORD>@<SERVER_URL>:5432/reliably"


# secrets encoding mechanism
CRYPTO_PROVIDER="cryptography"

## specify a random string here but don't change or you will not be able
## to read previously created secrets
CRYPTO_CRYPTOGRAPHY_SECRET_KEY="<secret>"
```

Make sure you keep this file as secure as possible. For instance, ensure only
the user runing the server has access to it.

