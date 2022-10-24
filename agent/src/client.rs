use reqwest;
use serde_json::{json, Value};

use crate::agent::error::AgentError;
use crate::config::Config;

pub async fn fetch_from_reliably<T>(config: &Config, path: String) -> Result<Option<T>, AgentError>
where
    T: for<'de> serde::Deserialize<'de>,
{
    let req = reqwest::Client::new()
        .get(format!(
            "{}/api/v1/organization/{}{}",
            config.reliably.host, config.reliably.organization.id, path
        ))
        .header("Accept", "application/json")
        .header("Authorization".to_string(), format!("Bearer {}", config.reliably.agent.token))
        .send()
        .await;

    match req {
        Ok(response) => {
            match response.status() {
                reqwest::StatusCode::OK => {
                    match response.json::<T>().await {
                        Ok(resource) => Ok(Some(resource)),
                        Err(source) => {
                            println!("{:?}", source);
                            Ok(None)
                        }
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

pub async fn send_to_reliably<T, S>(
    config: &Config,
    path: String,
    payload: T,
) -> Result<Option<S>, AgentError>
where
    T: serde::Serialize,
    S: for<'de> serde::Deserialize<'de>,
{
    let req = reqwest::Client::new()
        .post(format!(
            "{}/api/v1/organization/{}{}",
            config.reliably.host, config.reliably.organization.id, path
        ))
        .header("Accept", "application/json")
        .header("Authorization".to_string(), format!("Bearer {}", config.reliably.agent.token))
        .json(&json!(&payload))
        .send()
        .await;

    match req {
        Ok(response) => {
            match response.status() {
                reqwest::StatusCode::OK => {
                    match response.json::<S>().await {
                        Ok(resource) => Ok(Some(resource)),
                        Err(source) => {
                            println!("{:?}", source);
                            Ok(None)
                        }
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
