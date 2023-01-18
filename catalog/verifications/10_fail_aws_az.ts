let verification = {
  title: "Losing an AZ should not impact availability",
  description: "Remove all subnets of a zone from the load balancer so that zone cannot be accessed anymore from the internet",
  tags: ["aws", "az", "elbv2"],
  contributions: {
    availability: "high",
    security: "none"
  },
  "steady-state-hypothesis": {
    title: "Users should always see the service available",
    probes: [
      {
        type: "action",
        name: "get-lb-unavailable-service-error-count-during-the-last-5m",
        tolerance: 0,
        provider: {
          type: "python",
          module: "chaosaws.cloudwatch.probes",
          func: "get_metric_statistics",
          arguments: {
            namespace: "AWS/ApplicationELB",
            metric_name: "HTTPCode_ELB_503_Count",
            dimension_name: "LoadBalancer",
            dimension_value: "${reliably_cloudwatch_dimension_value}",
            statistic: "Sum",
            duration: 300
          }
        }
      }
    ]
  },
  method: [
    {
      type: "action",
      name: "Simulate AZ Failure for ALB",
      provider: {
        type: "python",
        module: "azchaosaws.elbv2.actions",
        func: "fail_az",
        arguments: {
          az: "eu-central-1b",
          dry_run: false,
          tags: [
            {
              "Key": "${reliably_elbv2_tag_key}",
              "Value": "${reliably_elbv2_tag_value}"
            }
          ]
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
      name: "Recover AZ Failure for ALB",
      provider: {
        type: "python",
        module: "azchaosaws.elbv2.actions",
        func: "recover_az"
      }
    }
  ]
};