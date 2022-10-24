use chrono::{DateTime, Utc};
use reqwest;
use serde::{Deserialize, Serialize};
use serde_json::{json, Value};
use std::format;

use crate::agent::error::AgentError;
use crate::agent::k8s;
use crate::config::Config;

#[derive(Serialize, Deserialize, Debug)]
pub struct SnapshotItem {
    pub name: String,

    pub argument_name: String,

    #[serde(rename = "type")]
    pub value_type: SnapshotItemValueType,

    pub value: Value,
}

#[derive(Debug, serde::Deserialize, serde::Serialize)]
#[serde(untagged)]
pub enum SnapshotItemValue {
    String,
    Int(u64),
    Float(f64),
    Value,
}

#[derive(Debug, serde::Deserialize, serde::Serialize)]
pub enum SnapshotItemValueType {
    #[serde(rename = "string")]
    String,

    #[serde(rename = "int")]
    Int,

    #[serde(rename = "float")]
    Float,

    #[serde(rename = "mapping")]
    Mapping,

    #[serde(rename = "list")]
    List,
}

#[derive(Serialize, Deserialize, Debug)]
pub struct SnapshotService {
    pub service: String,
    pub data: Vec<SnapshotItem>,
}

#[derive(Serialize, Deserialize, Debug)]
pub struct SnapshotState {
    pub provider: String,
    pub collect_start_date: DateTime<Utc>,
    pub collect_end_date: DateTime<Utc>,
    pub collect_duration: i64,
    pub services: Vec<SnapshotService>,
}

#[derive(Serialize, Deserialize, Debug)]
pub struct SnapshotMessage {
    pub agent_id: String,
    pub snapshot: SnapshotState,
}

pub async fn build_snapshot(config: &Config) -> Result<SnapshotState, AgentError> {
    let start = Utc::now();

    let mut services: Vec<SnapshotService> = Vec::new();

    if config.reliably.snapshot.providers.kubernetes.enabled {
        if let Ok(k8s_states) = k8s::build_services_states().await {
            services.extend(k8s_states);
        }
    }

    let end = Utc::now();
    let duration = end - start;

    let state = SnapshotState {
        provider: "kubernetes".to_string(),
        collect_start_date: start,
        collect_end_date: end,
        collect_duration: duration.num_microseconds().unwrap(),
        services,
    };

    Ok(state)
}

pub async fn send_snapshot(config: &Config, snapshot: SnapshotState) -> Result<(), AgentError> {
    let msg = SnapshotMessage { agent_id: config.reliably.agent.id.clone(), snapshot };

    let req = reqwest::Client::new()
        .post(format!(
            "{}/api/v1/organization/{}/snapshots",
            config.reliably.host, config.reliably.organization.id
        ))
        .header("Content-Type", "application/json")
        .header("Authorization".to_string(), format!("Bearer {}", config.reliably.agent.token))
        .json(&json!(&msg))
        .send()
        .await;

    match req {
        Ok(response) => {
            match response.status() {
                reqwest::StatusCode::CREATED => {
                    match response.json::<Value>().await {
                        Ok(_parsed) => Ok(()),
                        Err(source) => Err(AgentError::Parsing { source }),
                    }
                },
                reqwest::StatusCode::UNAUTHORIZED => {
                    Err(AgentError::Unauthorized {
                        advice: "ensure the Reliably token is set in the configuration file or as RELIABLY_AGENT_TOKEN".to_string()
                    })
                },
                code => {
                    match response.json::<Value>().await {
                        Ok(msg) => Err(AgentError::Unknown { error: format!("error {}: {}", String::from(code.as_str()), msg) }),
                        Err(source) => Err(AgentError::Client { source })
                    }
                }
            }
        },
        Err(source) => Err(AgentError::Client { source })
    }
}
