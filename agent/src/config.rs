use figment::providers::Env;
use serde::{Deserialize, Serialize};

#[derive(Deserialize, Serialize)]
pub struct Organization {
    pub id: String,
}

impl Default for Organization {
    fn default() -> Self {
        Organization { id: "".into() }
    }
}

#[derive(Deserialize, Serialize)]
pub struct Agent {
    pub id: String,
    pub token: String,
}

impl Default for Agent {
    fn default() -> Self {
        Agent { id: "".into(), token: "".into() }
    }
}

#[derive(Default, Deserialize, Serialize)]
pub struct SnapshotProviderKubernetes {
    pub enabled: bool,
}

#[derive(Default, Deserialize, Serialize)]
pub struct SnapshotProvider {
    pub kubernetes: SnapshotProviderKubernetes,
}

#[derive(Default, Deserialize, Serialize)]
pub struct Snapshot {
    pub providers: SnapshotProvider,
}

#[derive(Serialize, Deserialize, Debug)]
pub struct DeploymentProviderGitHub {
    pub enabled: bool,
    pub owner: String,
    pub repo: String,
    pub env_name: String,
    pub token: String,
    pub branch: String,
}

impl Default for DeploymentProviderGitHub {
    fn default() -> Self {
        DeploymentProviderGitHub {
            enabled: false,
            token: match Env::var("GITHUB_TOKEN") {
                Some(value) => value,
                None => "".to_string(),
            },
            branch: match Env::var("GITHUB_REF_NAME") {
                Some(value) => value,
                None => "main".to_string(),
            },
            owner: match Env::var("GITHUB_REPOSITORY_OWNER") {
                Some(value) => value,
                None => "".to_string(),
            },
            repo: match Env::var("GITHUB_REPOSITORY_NAME") {
                Some(value) => value,
                None => "".to_string(),
            },
            env_name: match Env::var("GITHUB_ENV_NAME") {
                Some(value) => value,
                None => "".to_string(),
            },
        }
    }
}

#[derive(Default, Serialize, Deserialize, Debug)]
pub struct DeploymentProviders {
    pub github: DeploymentProviderGitHub,
}

#[derive(Default, Deserialize, Serialize)]
pub struct Deployment {
    pub providers: DeploymentProviders,
}

#[derive(Deserialize, Serialize)]
pub struct Reliably {
    pub host: String,
    pub agent: Agent,
    pub organization: Organization,
    pub snapshot: Snapshot,
    pub deployment: Deployment,
}

impl Default for Reliably {
    fn default() -> Self {
        Reliably {
            host: "https://app.reliably.com".into(),
            agent: Agent::default(),
            organization: Organization::default(),
            snapshot: Snapshot::default(),
            deployment: Deployment::default(),
        }
    }
}

#[derive(Default, Deserialize, Serialize)]
pub struct Config {
    pub reliably: Reliably,
}
