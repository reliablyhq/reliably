variable "google_project" {}
variable "google_billing_acount" {}
variable "google_org_id" {}
variable "google_region" {}
variable "team_plan_price_id" {}
variable "stripe_api_key" {}
variable "stripe_webhook_secret" {}
variable "domain" {}
variable "proxy_domain" {}
variable "backend_image_name" {}
variable "frontend_image_name" {}
variable "job_image_name" {}
variable "job_project_id" {}

# these will be filled from environment variables
variable "otel_endpoint" {}
variable "otel_api_key" {}
variable "otel_enable_gcp" {}
variable "oauth_github_client_id" {}
variable "oauth_github_client_secret" {}
variable "oauth_google_client_id" {}
variable "oauth_google_client_secret" {}
variable "session_key" {}
variable "active_campaign_url" {}
variable "active_campaign_key" {}
variable "active_campaign_new_user_list" {}
variable "stripe_scale_plan_id" {}
variable "stripe_start_plan_id" {}

# pypi
variable "registry_public_base_url" {}
variable "registry_internal_base_url" {}
variable "proxy_image_name" {}

# chaostoolkit
variable "ctk_releases_checker_domain" {}

# chaosiq
variable "chaosiq_domain" {}

# features
variable "feature_enable_container_deployment" {
  default = "0"
}
variable "feature_enable_k8s_deployment" {
  default = "0"
}
variable "feature_enable_email_login" {
  default = "0"
}

# assistant
variable "openai_api_key" {}
variable "assistant_scenario_enabled" {}
variable "assistant_max_tokens" {}
variable "assistant_lib_file" {}


# taken from https://github.com/GoogleCloudPlatform/terraform-google-cloud-run/blob/main/modules/secure-cloud-run-core/variables.tf
variable "default_rules" {
  description = "Default rule for Cloud Armor."
  default = {
    default_rule = {
      action         = "allow"
      priority       = "2147483647"
      versioned_expr = "SRC_IPS_V1"
      src_ip_ranges  = ["*"]
      description    = "Default allow all rule"
    }
  }
  type = map(object({
    action         = string
    priority       = string
    versioned_expr = string
    src_ip_ranges  = list(string)
    description    = string
  }))
}

// see https://cloud.google.com/armor/docs/waf-rules
variable "owasp_rules" {
  description = "These are additional Cloud Armor rules for SQLi, XSS, LFI, RCE, RFI, Scannerdetection, Protocolattack and Sessionfixation (requires Cloud Armor default_rule)."
  default = {
    rule_sqli = {
      action     = "deny(403)"
      priority   = "1000"
      expression = "evaluatePreconfiguredWaf('sqli-v33-stable', {'sensitivity': 1}) || evaluatePreconfiguredWaf('sqli-v33-stable', {'sensitivity': 2})"
    }
    rule_xss = {
      action     = "deny(403)"
      priority   = "1001"
      expression = "evaluatePreconfiguredWaf('xss-v33-stable', {'sensitivity': 1})"
    }
    rule_lfi = {
      action     = "deny(403)"
      priority   = "1002"
      expression = "evaluatePreconfiguredExpr('lfi-v33-stable')"
    }
    rule_canary = {
      action     = "deny(403)"
      priority   = "1003"
      expression = "evaluatePreconfiguredWaf('rce-v33-stable', {'sensitivity': 1}) || evaluatePreconfiguredWaf('rce-v33-stable', {'sensitivity': 3})"
    }
    rule_rfi = {
      action     = "deny(403)"
      priority   = "1004"
      expression = "evaluatePreconfiguredExpr('rfi-v33-stable')"
    }
    rule_scannerdetection = {
      action     = "deny(403)"
      priority   = "1005"
      expression = "evaluatePreconfiguredExpr('scannerdetection-v33-stable')"
    }
    rule_protocolattack = {
      action     = "deny(403)"
      priority   = "1006"
      expression = "evaluatePreconfiguredExpr('protocolattack-v33-stable')"
    }
    rule_sessionfixation = {
      action     = "deny(403)"
      priority   = "1007"
      expression = "evaluatePreconfiguredExpr('sessionfixation-v33-stable')"
    }
    rule_sessionfixation = {
      action     = "deny(403)"
      priority   = "1008"
      expression = "evaluatePreconfiguredExpr('cve-canary')"
    }
  }
  type = map(object({
    action     = string
    priority   = string
    expression = string
  }))
}
