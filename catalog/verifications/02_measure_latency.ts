let verification = {
  version: "1.0.0",
  title: "Latency remains under 200ms",
  description:
    "Verify that our endpoint responds under a reasonable amount of time",
  tags: ["latency", "http"],
  configuration: {
    reliably_latency: 0.2,
    reliably_url: "https://reliably.com",
  },
  "steady-state-hypothesis": {
    title: "capture-response-time-and-verify-it",
    probes: [
      {
        type: "probe",
        name: "measure-endpoint-response-time",
        tolerance: {
          type: "probe",
          name: "validate-response-time",
          provider: {
            type: "python",
            module: "chaosreliably.activities.http.tolerances",
            func: "response_time_must_be_under",
            arguments: {
              latency: "${reliably_latency}",
            },
          },
        },
        provider: {
          type: "python",
          module: "chaosreliably.activities.http.probes",
          func: "measure_response_time",
          arguments: {
            url: "${reliably_url}",
          },
        },
      },
    ],
  },
  method: [],
};
