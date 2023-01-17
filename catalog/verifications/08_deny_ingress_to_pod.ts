let verification = {
  version: "1.0.0",
  title: "Losing ingress into pods should be alerted in some capacity",
  description: "Ingress loss to pods is a pretty bad condition that we need to monitor for",
  tags: ["kubernetes", "pod", "ingress"],
  contributions: {
    availability: "high",
    security: "none",
    performance: "none",
  },
  method: [
    {
      type: "action",
      name: "deny-ingress-to-pods",
      provider: {
        type: "python",
        module: "chaosk8s.networking.actions",
        func: "deny_all_ingress",
        arguments: {
            label_selectors: "${reliably_pod_label_selectors}"
        }
      },
      pauses: {
        after: "${reliably_ingress_loss_wait_time}"
      }
    }
  ],
  rollbacks: [
    {
      type: "action",
      name: "undo-deny-ingress-from-pods",
      provider: {
        type: "python",
        module: "chaosk8s.networking.actions",
        func: "remove_deny_all_ingress",
      },
      pauses: {
        after: "${reliably_ingress_back_wait_time}"
      }
    }
  ]
};