# Reliably Monorepo

## TO-DO:

### Terraform
- Separate project/bucket for Terraform state of all projects
- Project
- IAM Roles
- VPC
- Load Balancer
- GCP Managed Secrets
- TLS
- Output IP of LB for DNS updates later
- Cloud Run*
- Cloud SQL - Postgres latest*

*Separate Terraform for api

### Additional Notes

- Easily deployed in new projects/environments
- Protect against accidental deletion of PSQL with Terraform permissions, configuration options, recovery, etc...
- Consider options for scalable data storage (non-application data)
- Logging/Monitoring with GCP Ops, Tracing with Onicom/OpenTracing
- Consider risk of someone overwriting on a production project by simply including the same project id, how can we protect from this?