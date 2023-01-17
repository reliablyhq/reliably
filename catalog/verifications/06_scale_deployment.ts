let verification = {
  version: "1.0.0",
  title: "Scaling deployment down has minimum impact over our availability",
  description: "How far down can we scale our deployment and still meet our criteria",
  tags: ["kubernetes", "deployment"],
  contributions: {
    availability: "high",
    security: "none",
    performance: "none",
  },
  method: [
    {
      type: "action",
      name: "scale-deployment-down",
      provider: {
        type: "python",
        module: "chaosk8s.deployment.actions",
        func: "scale_deployment",
        arguments: {
          name: "${reliably_deployment_name}",
          replicas: "${reliably_deployment_down}"
        }
      },
      pauses: {
        after: "${reliably_deployment_scaling_wait_time}"
      }
    }
  ],
  rollbacks: [
    {
      type: "action",
      name: "scale-deployment-up",
      provider: {
        type: "python",
        module: "chaosk8s.deployment.actions",
        func: "scale_deployment",
        arguments: {
          name: "${reliably_deployment_name}",
          replicas: "${reliably_deployment_up}"
        }
      }
    }
  ]
};