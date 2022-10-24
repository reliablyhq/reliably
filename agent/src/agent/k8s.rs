use std::fmt::Debug;

use k8s_openapi::api::apps::v1::Deployment;
use k8s_openapi::api::apps::v1::ReplicaSet;
use k8s_openapi::api::apps::v1::StatefulSet;
use k8s_openapi::api::core::v1::Node;
use k8s_openapi::api::core::v1::Pod;
use k8s_openapi::api::core::v1::Service;
use k8s_openapi::apiextensions_apiserver::pkg::apis::apiextensions::v1::CustomResourceDefinition;
use k8s_openapi::{ListableResource, Metadata};
use kube::{
    Error,
    api::{Api, ListParams, Resource, ResourceExt},
    Client,
};
use serde::de::DeserializeOwned;
use serde_json::{json, Value};
use tracing::info;

use crate::agent::snapshot::{SnapshotItem, SnapshotItemValueType, SnapshotService};

fn get_state<T: Resource>(resource: &T) -> Vec<SnapshotItem> {
    let mut items = Vec::with_capacity(3);

    let mut ns = "default".to_string();
    let mut labels = json!({});

    let meta = resource.meta();
    if let Some(lbls) = meta.labels.as_ref() {
        labels = json!(lbls)
    }
    if let Some(namespace) = meta.namespace.as_ref() {
        ns = namespace.to_string()
    }

    items.push(SnapshotItem {
        name: "Namespace".to_string(),
        argument_name: "ns".to_string(),
        value_type: SnapshotItemValueType::String,
        value: Value::String(ns),
    });

    items.push(SnapshotItem {
        name: "Name".to_string(),
        argument_name: "name_pattern".to_string(),
        value_type: SnapshotItemValueType::String,
        value: Value::String(resource.name_any()),
    });

    items.push(SnapshotItem {
        name: "Selector".to_string(),
        argument_name: "label_selector".to_string(),
        value_type: SnapshotItemValueType::Mapping,
        value: labels,
    });

    items
}

async fn list_resources<T>(client: Client, service_name: String) -> Result<SnapshotService, Error>
where
    T: Clone + Default + Debug + DeserializeOwned + ListableResource + Resource + Metadata,
    <T as kube::Resource>::DynamicType: Default,
{
    let mut items = Vec::new();
    let api: Api<T> = Api::all(client);

    let lp = ListParams::default();
    let resources = api.list(&lp).await?;
    for r in resources.items.iter() {
        items.extend(get_state(r));
    }
    Ok(SnapshotService { service: service_name, data: items })
}

pub async fn build_services_states() -> Result<Vec<SnapshotService>, Error> {
    info!("building snapshort for Kubernetes resources");

    let client = Client::try_default().await?;

    let mut states: Vec<SnapshotService> = Vec::new();

    let pods = list_resources::<Pod>(client.clone(), "pod".to_string()).await?;
    states.push(pods);

    let deps = list_resources::<Deployment>(client.clone(), "deployment".to_string()).await?;
    states.push(deps);

    let nodes = list_resources::<Node>(client.clone(), "node".to_string()).await?;
    states.push(nodes);

    let replicatsets =
        list_resources::<ReplicaSet>(client.clone(), "replicaset".to_string()).await?;
    states.push(replicatsets);

    let services = list_resources::<Service>(client.clone(), "service".to_string()).await?;
    states.push(services);

    let statefulsets =
        list_resources::<StatefulSet>(client.clone(), "statefulset".to_string()).await?;
    states.push(statefulsets);

    let crds =
        list_resources::<CustomResourceDefinition>(client.clone(), "crd".to_string()).await?;
    states.push(crds);

    Ok(states)
}
