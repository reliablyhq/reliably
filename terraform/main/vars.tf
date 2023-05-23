variable "google_root_folder_name" {}
variable "google_project" {}
variable "google_billing_acount" {}
variable "google_org_id" {}
variable "google_region" {}
variable "domain" {}
variable "proxy_domain" {}
variable "db_allow_ip" {}
variable "google_cloud_project" {}

variable "db_tier" {
  description = "database instance tier/size"
  type        = string
  default     = "db-g1-small"
}

variable "database" {
  description = "database name"
  default     = "reliably"
}
