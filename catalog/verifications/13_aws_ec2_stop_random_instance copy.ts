let verification = {
  title: "Losing a volume on an EC2 instance should be surfaced",
  description: "Losing a volume on an EC2 instance is not a trivial signal and should be dealt with urgently",
  tags: ["aws", "az", "ec2", "volume"],
  contributions: {
    availability: "high",
    security: "none"
  },
  method: [
    {
      type: "action",
      name: "stop a random EC2 instance",
      provider: {
        type: "python",
        module: "chaosaws.ec2.actions",
        func: "stop_instance",
        arguments: {
          az: "${reliably_az}",
          filters: [],
        }
      },
      pauses: {
        after: "${reliably_change_duration}"
      },
    }
  ],
};