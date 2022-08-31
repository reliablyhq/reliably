# Notes on Terraform Configuration

## Load Balancer -> Cloud Run Connection

Currently the main LB used in Reliably's infra was configured manually and encompassed other components outside this configuration. Due to a lack of support in GCP for adding paths to an existing url map through Terraform, currently this configuration only declares an NEG and backend service. The path rule within the existing URL map is then added manually.

**Important:** if the backend service or NEG declared in this configuration changes, it may no longer receive requests until the url map is manually updated.

The path configured manually states that:
- requests with path: `/slack-alerts`
- route to: backend service of cloud run slack-alerts service for that environment