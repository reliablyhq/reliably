use chrono::{DateTime, Utc};
use serde::{Deserialize, Serialize};

use crate::agent::error::AgentError;
use crate::client::fetch_from_reliably;
use crate::config::Config;

#[derive(Serialize, Deserialize, Debug)]
pub struct PlanDeployment {
    pub deployment_id: String,
}

#[derive(Serialize, Deserialize, Debug)]
#[allow(clippy::upper_case_acronyms)]
pub enum PlanEnvironmentType {
    #[serde(rename = "github")]
    GitHub,

    #[serde(rename = "gcp")]
    GCP,
}

impl PlanEnvironmentType {
    fn github() -> Self {
        PlanEnvironmentType::GitHub
    }
    fn gcp() -> Self {
        PlanEnvironmentType::GCP
    }
}

#[derive(Serialize, Deserialize, Debug)]
#[serde(untagged)]
pub enum PlanEnvironment {
    PlanGitHubEnvironment {
        #[serde(rename = "type", default = "PlanEnvironmentType::github")]
        plan_type: PlanEnvironmentType,

        name: String,
    },
    PlanGCPEEnvironment {
        #[serde(rename = "type", default = "PlanEnvironmentType::gcp")]
        plan_type: PlanEnvironmentType,
    },
}

#[derive(Serialize, Deserialize, Debug)]
pub enum PlanScheduleType {
    #[serde(rename = "now")]
    Now,

    #[serde(rename = "cron")]
    Cron,
}

#[derive(Serialize, Deserialize, Debug)]
pub struct PlanSchedule {
    #[serde(rename = "type")]
    pub schedule_type: PlanScheduleType,
}

#[derive(Serialize, Deserialize, Debug)]
pub struct PlanBase {
    pub environment: PlanEnvironment,
    pub deployment: PlanDeployment,
    pub schedule: PlanSchedule,
    pub experiments: Vec<String>,
}

#[derive(Serialize, Deserialize, Debug)]
pub struct Plan {
    pub id: String,

    pub created_date: Option<DateTime<Utc>>,

    pub definition: Option<PlanBase>,

    #[serde(rename = "ref")]
    pub reference: String,

    pub status: String,

    pub error: Option<String>,
}

pub async fn pull_next_plan(config: &Config, provider: &str) -> Result<Option<Plan>, AgentError> {
    fetch_from_reliably::<Plan>(
        config,
        format!("/plans/schedulables/next?deployment_type={}", provider),
    )
    .await
}

pub fn get_enabled_deployment_providers(config: &Config) -> Vec<String> {
    let mut providers: Vec<String> = vec![];
    let p = &config.reliably.deployment.providers;

    if p.github.enabled {
        providers.push("github".into());
    }

    providers
}
