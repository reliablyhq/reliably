FROM ubuntu:23.10 AS build-venv

ARG DEBIAN_FRONTEND=noninteractive

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc

WORKDIR /home/svc

COPY pyproject.toml pdm.lock README.md /home/svc/
COPY gitcopy/ /home/svc/.git
COPY docs/ /home/svc/docs
COPY reliably_app/ /home/svc/reliably_app
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential curl git libpq-dev gcc && \
    apt-get install -y python3.11 python3.11-dev python3-pip python3.11-venv && \
    export PDM_VERSION=2.7.4 && \
    curl -sSL https://raw.githubusercontent.com/pdm-project/pdm/main/install-pdm.py | python3 - && \
    export PATH=/root/.local/bin:$PATH && \
    pdm config python.use_venv true && \
    pdm install -v --prod -G gcp -G bot_slack --no-lock --no-editable && \
    chown --recursive svc:svc /home/svc && \
    apt-get remove -y build-essential git gcc && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

FROM ubuntu:23.10

ARG DEBIAN_FRONTEND=noninteractive

LABEL org.opencontainers.image.authors="Sylvain Hellegouarch <sylvain@reliably.com>"
LABEL org.opencontainers.image.vendor="Reliably"
LABEL org.opencontainers.image.url="https://reliably.com"
LABEL org.opencontainers.image.source="https://gtihub.com/reliablyhq/reliably/backend/Dockerfile"

RUN apt-get update && \
    groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc && \
    apt-get install -y --no-install-recommends python3.11 libpq5 curl ca-certificates && \
    mkdir -p /home/svc/bin && \
    chown svc:svc /home/svc/bin && \
    curl -Lo aws-iam-authenticator https://github.com/kubernetes-sigs/aws-iam-authenticator/releases/download/v0.6.10/aws-iam-authenticator_0.6.10_linux_amd64 && \
    chmod +x ./aws-iam-authenticator && \
    chown svc:svc ./aws-iam-authenticator && \
    mv ./aws-iam-authenticator /home/svc/bin/aws-iam-authenticator && \
    apt-get remove -y curl ca-certificates && \
    apt-get clean && \
    apt-get autoremove -y && \
    rm -rf /var/lib/apt/lists/*

COPY --from=build-venv --chown=svc:svc /home/svc/.venv /home/svc/.venv
WORKDIR /home/svc
COPY --chown=svc:svc ./entrypoint.sh entrypoint.sh
COPY --chown=svc:svc ./data/catalog.json catalog.json
USER 1001

ENV PATH="/home/svc/bin:/home/svc/.venv/bin:${PATH}"
ENV PYTHONPATH="/home/svc/.venv/lib"
ENV HOST "0.0.0.0"
ENV PORT 8090

ENTRYPOINT ["./entrypoint.sh"]
CMD ["reliably-server", "run", "--no-pid-file"]
