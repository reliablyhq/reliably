let verification = {
  title: "A spefific EC2 instance can be stopped without impacting our availability",
  description: "EC2 instances come and go, understand how this impact your system",
  tags: ["aws", "ec2"],
  contributions: {
    availability: "high",
    security: "none"
  },
  method: [
    {
      type: "action",
      name: "stop a EC2 instance",
      provider: {
        type: "python",
        module: "chaosaws.ec2.actions",
        func: "stop_instance",
        arguments: {
          instance_id: "${reliably_instance_id}",
        }
      },
      pauses: {
        after: "${reliably_change_duration}"
      },
    }
  ],
};