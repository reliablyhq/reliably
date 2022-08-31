variable "google_project" {}
variable "google_region" {}
variable "image_name" {}
variable "datastore_namespace" {}
variable "environment" {}
variable "authentication_endpoint" {}
variable "jwt_secret" {}
variable "port" {}
variable "token_storage_key" {}
variable "slack_client_id" {}
variable "slack_client_secret" {}
variable "redirect_uri" {}

variable "vpc_connector" {
  type        = string
  description = "The serverless VPC connector for cloud run instance to communicate with the other cloud run containers"
}