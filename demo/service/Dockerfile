FROM ubuntu:23.10 AS build-demo-venv

ARG DEBIAN_FRONTEND=noninteractive

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc

WORKDIR /home/svc

COPY pyproject.toml pdm.lock README.md /home/svc/
COPY app/ /home/svc/app
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential curl libpq-dev gcc && \
    apt-get install -y python3.11 python3.11-dev python3-pip python3.11-venv && \
    curl -sSL https://raw.githubusercontent.com/pdm-project/pdm/main/install-pdm.py | python3 - && \
    export PATH=/root/.local/bin:$PATH && \
    pdm config python.use_venv true && \
    pdm venv create -w venv  python3.11 && \
    pdm install -v --prod -G gcp --no-lock --no-editable && \
    chown --recursive svc:svc /home/svc && \
    apt-get remove -y build-essential gcc && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

FROM ubuntu:23.10

ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update && \
    groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc && \
    apt-get install -y --no-install-recommends ca-certificates python3.11 libpq5 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

COPY --from=build-demo-venv --chown=svc:svc /home/svc/.venv /home/svc/.venv

WORKDIR /home/svc
COPY --chown=svc:svc ./entrypoint.sh entrypoint.sh
USER 1001
ENV PATH="/home/svc/.venv/bin:${PATH}"
ENV PYTHONPATH="/home/svc/.venv/lib"
ENV PORT 8090

ENTRYPOINT ["./entrypoint.sh"]
CMD ["uvicorn", "--host", "0.0.0.0", "--no-server-header", "--proxy-headers", "--forwarded-allow-ips", "*", "app.main:app"]
