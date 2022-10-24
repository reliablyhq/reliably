use thiserror::Error;
use miette::Diagnostic;
use reqwest;

#[derive(Error, Debug, Diagnostic)]
pub enum AgentError {
    #[error("could not be identified by the Reliably server")]
    #[diagnostic(code(reliably::agent::unauthorized))]
    Unauthorized {
        #[help]
        advice: String,
    },


    #[error("failed to parse Reliably's response")]
    #[diagnostic(code(reliably::agent::parsing))]
    Parsing {
        #[source]
        source: reqwest::Error,
    },

    #[error("failed to communicate with Reliably")]
    #[diagnostic(code(reliably::agent::parsing))]
    Client {
        #[source]
        source: reqwest::Error,
    },

    #[error("an unknown error occured")]
    #[diagnostic(code(reliably::agent::unknown))]
    Unknown {
        #[help]
        error: String,
    }
}
