let verification = {
  version: "1.0.0",
  title: "Losing egress from pods should be alerted in some capacity",
  description: "Egress loss from pods is a pretty bad condition that we need to monitor for",
  tags: ["kubernetes", "pod", "egress"],
  contributions: {
    availability: "high",
    security: "none",
    performance: "none",
  },
  method: [
    {
      type: "action",
      name: "deny-egress-from-pods",
      provider: {
        type: "python",
        module: "chaosk8s.networking.actions",
        func: "deny_all_egress",
        arguments: {
            label_selectors: "${reliably_pod_label_selectors}"
        }
      },
      pauses: {
        after: "${reliably_egress_loss_wait_time}"
      }
    }
  ],
  rollbacks: [
    {
      type: "action",
      name: "undo-deny-egress-from-pods",
      provider: {
        type: "python",
        module: "chaosk8s.networking.actions",
        func: "remove_deny_all_egress",
      },
      pauses: {
        after: "${reliably_egress_back_wait_time}"
      }
    }
  ]
};