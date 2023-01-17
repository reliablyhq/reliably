let verification = {
  version: "1.0.0",
  title: "Temporarily losing capacity does not impact our availability while under traffic",
  description: "Evaluate the impact of randomly losing a bit of capacity in the a service while we witness traffic into our service. This may inform us if we need to increase or decrease it.",
  tags: ["kubernetes", "pod"],
  contributions: {
    availability: "high",
    security: "none",
    performance: "none",
  },
  "steady-state-hypothesis": {
    title: "no errors were triggered by a brief loss of capacity",
    probes: [
      {
        type: "probe",
        name: "check-endpoint-did-not-respond-with-an-http-error",
        tolerance: true,
        provider: {
          type: "python",
          module: "chaosreliably.activities.load.probes",
          func: "load_test_result_field_should_be",
          arguments: {
            result_filepath: "./load-test-results.json",
            field: "num_failures",
            expect: 0
          }
        }
      }
    ]
  },
  method: [
    {
      type: "action",
      name: "inject-traffic-into-endpoint",
      background: true,
      provider: {
        type: "python",
        module: "chaosreliably.activities.load.actions",
        func: "inject_gradual_traffic_into_endpoint",
        arguments: {
          endpoint: "${reliably_endpoint_under_test}",
          step_duration: "${reliably_step_duration}",
          step_additional_vu: "${reliably_number_of_new_vu_per_iteration}",
          vu_per_second_rate: "${reliably_vu_per_second}",
          test_duration: "${reliably_load_test_duration}",
          results_json_filepath: "./load-test-results.json"
        }
      }
    },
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
        before: "${reliably_pod_deletion_wait_time}"
      }
    }
  ]
};