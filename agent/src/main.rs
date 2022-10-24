use async_trait::async_trait;
use clap::{Parser, Subcommand};
use figment::{
    providers::{Env, Format, Serialized, Toml},
    Figment,
};
use miette::{Report, Result};
use std::path::PathBuf;
use tokio::time::Duration;
use tokio_graceful_shutdown::{IntoSubsystem, SubsystemHandle, Toplevel};
use tracing::*;

mod agent;
pub mod config;
pub mod client;

#[derive(Debug, Parser)]
#[command(author, version, about, long_about = None)]
struct Cli {
    name: Option<String>,

    #[arg(short, long, value_name = "FILE", default_value = "reliably.toml")]
    config: Option<PathBuf>,

    #[arg(short, long, action = clap::ArgAction::Count)]
    debug: u8,

    #[command(subcommand)]
    command: Option<Commands>,
}

#[derive(Subcommand, Debug)]
enum Commands {
    Agent {
        #[arg(short, long)]
        list: bool,
    },
}

struct AgentSubsystem {
    cfg: config::Config,
}

#[async_trait]
impl IntoSubsystem<miette::Report> for AgentSubsystem {
    async fn run(self, _subsys: SubsystemHandle) -> Result<()> {
        info!("Reliably agent started");

        let snapshot = agent::snapshot::build_snapshot(&self.cfg).await?;
        agent::snapshot::send_snapshot(&self.cfg, snapshot).await?;

        let providers = agent::plan::get_enabled_deployment_providers(&self.cfg);
        for p in providers.into_iter() {
            if let Some(plan) = agent::plan::pull_next_plan(&self.cfg, &p).await? {
                info!("Processing plan {}", plan.id);
                if let Err(source) = agent::github::execute_plan(&self.cfg, &plan).await {
                    println!("{:?}", source)
                } 
            }
        }

        info!("Reliably agent stopped");

        Ok(())
    }
}

#[tokio::main]
async fn main() -> Result<()> {
    tracing_subscriber::fmt::init();

    let args = Cli::parse();
    let cfg: config::Config;

    if let Some(config_path) = args.config.as_deref() {
        cfg = Figment::from(Serialized::defaults(config::Config::default()))
            .merge(Toml::file(config_path))
            .merge(Env::raw().split("_"))
            .extract()
            .map_err(Report::msg)?;
    } else {
        cfg = Figment::from(Serialized::defaults(config::Config::default()))
            .merge(Env::raw().split("_"))
            .extract()
            .map_err(Report::msg)?;
    }

    let task = AgentSubsystem { cfg };

    match args.command {
        Some(Commands::Agent { list: _ }) => Toplevel::new()
            .start("agent", task.into_subsystem())
            .catch_signals()
            .handle_shutdown_requests(Duration::from_millis(1000))
            .await
            .map_err(Into::into),
        None => Ok(()),
    }
}
