use serde::{Deserialize, Serialize};
use figment::providers::Env;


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

#[derive(Deserialize, Serialize)]
pub struct SnapshotProviderKubernetes {
    pub enabled: bool,
}

impl Default for SnapshotProviderKubernetes {
    fn default() -> Self {
        SnapshotProviderKubernetes { enabled: false } 
    }
}

#[derive(Deserialize, Serialize)]
pub struct SnapshotProvider {
    pub kubernetes: SnapshotProviderKubernetes,
}

impl Default for SnapshotProvider {
    fn default() -> Self {
        SnapshotProvider { kubernetes: SnapshotProviderKubernetes::default() }
    }
}

#[derive(Deserialize, Serialize)]
pub struct Snapshot {
    pub providers: SnapshotProvider,
}

impl Default for Snapshot {
    fn default() -> Self {
        Snapshot { providers: SnapshotProvider::default() }
    }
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
                None => "".to_string()
            },
            branch: match Env::var("GITHUB_REF_NAME") {
                Some(value) => value,
                None => "main".to_string()
            },
            owner: match Env::var("GITHUB_REPOSITORY_OWNER") {
                Some(value) => value,
                None => "".to_string()
            },
            repo: match Env::var("GITHUB_REPOSITORY_NAME") {
                Some(value) => value,
                None => "".to_string()
            },
            env_name: match Env::var("GITHUB_ENV_NAME") {
                Some(value) => value,
                None => "".to_string()
            },
        }
    }
}

#[derive(Serialize, Deserialize, Debug)]
pub struct DeploymentProviders {
    pub github: DeploymentProviderGitHub
}

impl Default for DeploymentProviders {
    fn default() -> Self {
        DeploymentProviders { github: DeploymentProviderGitHub::default() }
    }
}

#[derive(Deserialize, Serialize)]
pub struct Deployment {
    pub providers: DeploymentProviders,
}

impl Default for Deployment {
    fn default() -> Self {
        Deployment { providers: DeploymentProviders::default() }
    }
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
            deployment: Deployment::default()
        }
    }
}

#[derive(Deserialize, Serialize)]
pub struct Config {
    pub reliably: Reliably,
}

impl Default for Config {
    fn default() -> Self {
        Config {
            reliably: Reliably::default(),
        }
    }
}
