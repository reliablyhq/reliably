use octorust::{
    auth::Credentials,
    types::{
        GitCommit, GitCreateCommitRequest, GitCreateTagRequestType, GitCreateTreeRequest,
        GitCreateTreeRequestData, GitCreateTreeRequestMode, GitRef, GitTreeData,
        GitUpdateRefRequest,
    },
    Client,
};

use chrono::Utc;
use serde_json::{json, Value};

use crate::agent::plan::Plan;
use crate::config::Config;

pub async fn execute_plan(config: &Config, plan: &Plan) -> Result<(), reqwest::Error> {
    let p = &config.reliably.deployment.providers;
    let c = &p.github;

    let repo = c.repo.as_str();
    let owner = c.owner.as_str();
    let branch = c.branch.as_str();
    let token = c.token.as_str();
    let env_name = c.env_name.as_str();
    let experiment_id = &plan.definition.as_ref().unwrap().experiments[0];

    let experiment: Value = reqwest::Client::new()
        .get(format!(
            "{}/api/v1/organization/{}/experiments/{}",
            config.reliably.host, config.reliably.organization.id, experiment_id
        ))
        .header("Accept", "application/json")
        .header("Authorization".to_string(), format!("Bearer {}", config.reliably.agent.token))
        .send()
        .await?
        .json()
        .await?;

    let gh =
        Client::new(String::from("Reliably"), Credentials::Token(String::from(token))).unwrap();

    let git = gh.git();

    let refname = format!("heads/{}", branch);
    let ref_: GitRef = git.get_ref(owner, repo, refname.as_str()).await.unwrap();
    let last_sha = ref_.object.sha;

    let mut action = String::from(WORKFLOW);

    let now = format!("{}", Utc::now().format("%Y%m%d%H%M%S"));
    action = action.replace("{dt}", now.as_str());
    action = action.replace("{envname}", env_name);
    action = action.replace("{plan_id}", &plan.id.as_str());

    let tree_ref: GitTreeData = git
        .create_tree(
            owner,
            repo,
            &GitCreateTreeRequestData {
                base_tree: last_sha.clone(),
                tree: vec![
                    GitCreateTreeRequest {
                        path: format!(".github/workflows/action-{}.yaml", plan.id),
                        mode: Some(GitCreateTreeRequestMode::FileBlob),
                        type_: Some(GitCreateTagRequestType::Blob),
                        content: action,
                        sha: "".into(),
                    },
                    GitCreateTreeRequest {
                        path: format!("plans/{}/experiment.json", plan.id),
                        mode: Some(GitCreateTreeRequestMode::FileBlob),
                        type_: Some(GitCreateTagRequestType::Blob),
                        content: json!(experiment["definition"]).to_string(),
                        sha: "".into(),
                    },
                ],
            },
        )
        .await
        .unwrap();

    let commit_ref: GitCommit = git
        .create_commit(
            owner,
            repo,
            &GitCreateCommitRequest {
                author: None,
                committer: None,
                message: "Hello there".into(),
                parents: vec![last_sha.clone()],
                signature: "".into(),
                tree: tree_ref.sha,
            },
        )
        .await
        .unwrap();

    git.update_ref(
        owner,
        repo,
        refname.as_str(),
        &GitUpdateRefRequest { sha: commit_ref.sha, force: Some(true) },
    )
    .await
    .unwrap();

    Ok(())
}

const WORKFLOW: &str = r#"name: Reliably Plan [{plan_id}]

on:
  push:
    paths:
    - "plans/{plan_id}/**"
    branches:
    - main

jobs:
  run-experiment:
    runs-on: ubuntu-latest
    environment: {envname}
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.10'
    - name: Install dependencies
      run: |
        python -m pip install --prefer-binary -q -U pip setuptools wheel
        pip install --prefer-binary -U chaostoolkit
        if [[ -f requirements.txt ]]; then
            pip install --prefer-binary --no-cache-dir -r requirements.txt
        fi
    - name: Run experiment
      working-directory: ./plans/{plan_id}
      env:
        RELIABLY_HOST: app.reliably.dev
        RELIABLY_TOKEN: ${{ secrets.RELIABLY_TOKEN }}
        AWS_REGION: ${{ secrets.AWS_REGION }}
        AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
        AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
        OTEL_EXPORTER_OTLP_TRACES_HEADERS: ${{ secrets.OTEL_EXPORTER_OTLP_TRACES_HEADERS }}
        SLACK_TOKEN: ${{ secrets.SLACK_TOKEN }}
      run : |
        export PATH=$PATH:../../bin
        chaos run \
            --rollback-strategy=always \
            --journal-path=journal-{dt}.json \
            experiment.json
    - name: Store results
      working-directory: ./plans/{plan_id}
      run: |
        mkdir {dt}
        mv chaostoolkit.log {dt}/chaostoolkit.log
        mv journal-{dt}.json {dt}/journal.json
        git config user.name "${GITHUB_ACTOR}"
        git config user.email "${GITHUB_ACTOR}@users.noreply.github.com"
        git add {dt}
        git commit -s -m "Plan {plan_id} [{dt}]"
        git pull --rebase origin main
        git push
      env:
        GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        GITHUB_ACTOR: ${{ github.actor }}
"#;
