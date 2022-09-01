# resource "google_compute_url_map" "default" {
#   project         = google_project.project.project_id
#   name            = "${ google_project.project.id }-urlmap"

# }

# module "lb-http" {
#   source            = "GoogleCloudPlatform/lb-http/google//modules/serverless_negs"
#   version           = "~> 4.4"

#   project           = google_project.project.id
#   name              = "${ google_project.project.id }-lb"
#   url_map           = google_compute_url_map.default.id

#   ssl                             = true
#   managed_ssl_certificate_domains = [var.domain]
#   https_redirect                  = true
#   backends = {
#     default = {
#       description                     = null
#       enable_cdn                      = false
#       custom_request_headers          = null
#       custom_response_headers         = null
#       security_policy                 = null


#       log_config = {
#         enable = true
#         sample_rate = 1.0
#       }

#       groups = [
#         {
#           # Your serverless service should have a NEG created that's referenced here.
#         #   group = google_compute_region_network_endpoint_group.default.id
#         }
#       ]

#       iap_config = {
#         enable               = false
#         oauth2_client_id     = null
#         oauth2_client_secret = null
#       }
#     }
#   }
# }