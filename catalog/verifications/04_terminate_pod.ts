let verification = {
  version: "1.0.0",
  title: "Temporarily losing capacity does not impact our availability",
  description: "Evaluate the impact of randomly losing a bit of capacity in the a service. This may inform us if we need to increase or decrease it.",
  tags: ["kubernetes", "pod"],
  contributions: {
    availability: "high",
    security: "none",
    performance: "none",
  },
  method: [
    {
      type: "action",
      name: "terminate-service-pod",
      provider: {
        type: "python",
        module: "chaosk8s.pod.actions",
        func: "terminate_pods",
        arguments: {
          label_selector: "${reliably_pod_label_selector}"
        }
      },
      pauses: {
        after: "${reliably_pod_deletion_wait_time}"
      }
    }
  ]
};