let verification = {
  title: "Losing a role policy on an ARN should be surfaced",
  description: "An ARN change in role policies should be understood as a problem in our system",
  tags: ["aws", "policy"],
  contributions: {
    availability: "medium",
    security: "high"
  },
  method: [
    {
      type: "action",
      name: "detach role policy from ARN",
      provider: {
        type: "python",
        module: "chaosaws.iam.actions",
        func: "detach_role_policy",
        arguments: {
          arn: "${reliably_arn_name}",
          role_name: "${reliably_role_name}",
        }
      },
      pauses: {
        after: "${reliably_change_duration}"
      },
    }
  ],
  rollbacks: [
    {
      type: "action",
      name: "attach role policy to ARN",
      provider: {
        type: "python",
        module: "chaosaws.iam.actions",
        func: "attach_role_policy",
        arguments: {
          arn: "${reliably_arn_name}",
          role_name: "${reliably_role_name}",
        }
      },
    }
  ]
};