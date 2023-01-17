let verification = {
  title: "Route53 needs a VPC to route traffic",
  description: "Route53 can only perform routing if vpc is properly associated to a zone",
  tags: ["aws", "vpc", "route53"],
  contributions: {
    availability: "high",
    security: "none"
  },
  method: [
    {
      type: "action",
      name: "disassociate vpc from route53",
      provider: {
        type: "python",
        module: "chaosaws.route53.actions",
        func: "disassociate_vpc_from_zone",
        arguments: {
          zone_id: "${reliably_zone_id}",
          vpc_id: "${reliably_vpc_id}",
          vpc_region: "${reliably_vpc_region}",
          comment: "${reliably_detach_operation_comment}",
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
      name: "associate vpc to route53",
      provider: {
        type: "python",
        module: "chaosaws.route53.actions",
        func: "associate_vpc_with_zone",
        arguments: {
          zone_id: "${reliably_zone_id}",
          vpc_id: "${reliably_vpc_id}",
          vpc_region: "${reliably_vpc_region}",
          comment: "${reliably_attach_operation_comment}",
        }
      },
      pauses: {
        after: "${reliably_change_duration}"
      },
    }
  ],
};