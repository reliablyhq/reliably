variable "google_project" {}
variable "google_billing_acount" {}
variable "google_org_id" {}
variable "google_region" {}
variable "team_plan_price_id" {}
variable "stripe_api_key" {}
variable "domain" {}
variable "backend_image_name" {}
variable "frontend_image_name" {}

# these will be filled from environment variables
variable "otel_endpoint" {}
variable "otel_api_key" {}
variable "oauth_github_client_id" {}
variable "oauth_github_client_secret" {}
variable "session_key" {}
variable "backend_service_url" {}
