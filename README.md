# Reliably Mono-repo

## Overview

This repo contains the frontend, backend, and infrastructure required to run Reliably. It uses Github Environments to define the required project to be deployed, which is created from scratch automatically with Terraform.

## New Project Creation

### Additional Notes

- If upon first deployment of a new project, there are reported issues with Google APIs, these may not have propagated yet. A simple re-run of failed jobs on the GH pipeline should work. There is a `depends_on` clause that helps prevent this, however it is worth noting.