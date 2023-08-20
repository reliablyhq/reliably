FROM python:3-slim AS build-venv

ARG DEBIAN_FRONTEND=noninteractive

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc

WORKDIR /home/svc

COPY pyproject.toml pdm.lock README.md /home/svc/
COPY docs/ /home/svc/docs
COPY reliably_app/ /home/svc/reliably_app
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential libpq-dev gcc && \
    pip install --no-cache-dir -q -U --disable-pip-version-check --prefer-binary pip && \
    pip install --no-cache-dir -q --prefer-binary setuptools wheel pdm && \
    pdm config python.use_venv false && \
    export PDM_BUILD_SCM_VERSION=0.0.0 && \
    pdm install --prod -G gcp -G onpremise -G bot_slack --no-lock --no-editable && \
    chown --recursive svc:svc /home/svc && \
    apt-get remove -y build-essential gcc && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

FROM python:3-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends libpq5 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc
COPY --from=build-venv --chown=svc:svc /home/svc/__pypackages__/3.11 /home/svc/pkgs

WORKDIR /home/svc
COPY --chown=svc:svc ./entrypoint.sh entrypoint.sh
USER 1001
ENV PATH="/home/svc/pkgs/bin:${PATH}"
ENV PYTHONPATH="/home/svc/pkgs/lib"
COPY --chown=svc:svc migrations migrations
USER 1001

WORKDIR /home/svc/migrations
RUN touch .env
ENTRYPOINT ["alembic"]
CMD ["upgrade", "head"]
