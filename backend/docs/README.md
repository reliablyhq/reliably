# Reliably Application server

Welcome to Reliably. This is the application server which serves the reliably
API used by Reliably services.

## Requirements

This application requires the following to run:

* A modern Linux distribution with systemd
* Python 3.11+
* Access to a PostgreSQL 14+ database
* Docker available to run the plans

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

We suggest you create two distinct users but you don't have to.

## Getting Started

### Install the application

Run following command:

```console
$ pip install \
    -U \
    --disable-pip-version-check \
    --prefer-binary \
    --require-hashes \
    --no-cache-dir \
    --extra-index-url=https://packages.reliably.com/pypi \
    reliably-app-[onpremise]
```

The username and password should have been given to you by Reliably staff
as well. You may save them in your keyring but make sure they are
properly secured.

You may use the same command to update Reliably.

### View the version

Run the following command:

```console
$ reliably-server version
```

This may be handy when interacting with Reliably staff.

### View this Readme

Run the following command:

```console
$ reliably-server doc show-readme
```

### Initializating a configuration file

Run the following command:

```console
$ reliably-server config init --interactive
```

This will populate a `.env` file in the current directory with good default
values. It will prompt you for some additional information.

Feel free to review and edit that file.

### Populating the database

The first task is to ensure your database is properly populated. Once done,
this should be seldom required, only reliably informs you the schema has been
changed.

Run the following command:

```console
$ reliably-server db migrate
```

You can ask for the current moigration revision:

```console
$ reliably-server db revision
```

## Run Reliably

You can run the `reliably-server` process manually or via systemd. We will
focus on first running it manually and explain the systemd supervision in a
following section.

In the directory containing your `.env` file, run the following command:

```console
$ reliably-server run
```
