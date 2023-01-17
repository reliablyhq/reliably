let verification = {
  version: "1.0.0",
  title: "Certificate is always valid and has not expired",
  description:
    "Verify the certificate of a remote endpoint for particular aspects: expiration date, alternative subject names, issuer and fingerprint",
  tags: ["tls"],
  "steady-state-hypothesis": {
    title: "Capture certificate and perform the checks",
    probes: [
      {
        type: "probe",
        name: "capture-certificate",
        tolerance: {
          type: "probe",
          name: "verifiy-tls-certificate",
          provider: {
            type: "python",
            module: "chaosreliably.activities.tls.tolerances",
            func: "verify_tls_cert",
            arguments: {
              expire_after: "${reliably_expire_after}",
              alt_names: "${reliably_alt_names}",
              fingerprint_sha256: "${reliably_fingerprint}",
              issuer: "${reliably_issuer}",
            },
          },
        },
        provider: {
          type: "python",
          module: "chaosreliably.activities.tls.probes",
          func: "get_certificate_info",
          arguments: {
            host: "${reliably_host}",
            port: "${reliably_port}",
          },
        },
      },
    ],
  },
  method: [],
};
