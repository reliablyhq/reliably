let verification = {
  title: "A random EC2 instance can be stopped without impacting our availability",
  description: "EC2 instances come and go, understand how this impact your system",
  tags: ["aws", "az", "ec2"],
  contributions: {
    availability: "high",
    security: "none"
  },
  method: [
    {
      type: "action",
      name: "detach a random volume from random EC2 instances",
      provider: {
        type: "python",
        module: "chaosaws.ec2.actions",
        func: "detach_random_volume",
        arguments: {
          filters: [],
        }
      },
      pauses: {
        after: "${reliably_change_duration}"
      },
    }
  ],
};