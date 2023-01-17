let verification = {
  version: "1.0.0",
  title: "Teams can sustain a healthy capacity towards closing PRs",
  description:
    "Keep an eye on a team's health by reviewing how regularly PRs are closed in a repository. The goal is to understand if teams are over-committed and cannot respond to the influx of new work.",
  tags: ["github", "collaboration", "team", "ci"],
  contributions: {
    security: "low",
    performance: "none",
    availability: "low",
    quality: "high",
  },
  secrets: {
    kubernetes: {
      token: {
        type: "env",
        key: "KUBERNETES_TOKEN",
      },
    },
    myapp: {
      token: {
        type: "vault",
        path: "secrets/something",
      },
    },
    github: {
      token: "${reliably_gh_token}",
    },
  },
  "steady-state-hypothesis": {
    title: "Compute a ratio of closed PRs over a specific period of time",
    probes: [
      {
        type: "probe",
        name: "compute-pr-closing-ratio",
        tolerance: {
          type: "probe",
          name: "verifiy-closed-prs-ratio",
          provider: {
            type: "python",
            module: "chaosreliably.activities.gh.tolerances",
            func: "ratio_under",
            arguments: {
              target: "${reliably_gh_target}",
            },
          },
        },
        provider: {
          type: "python",
          module: "chaosreliably.activities.gh.probes",
          func: "closed_pr_ratio",
          arguments: {
            repo: "${reliably_gh_repo}",
            base: "${reliably_gh_base}",
            window: "${reliably_gh_window}",
          },
        },
      },
    ],
  },
  method: [],
};