FROM ubuntu:rolling AS build-venv

ARG DEBIAN_FRONTEND=noninteractive
ARG PYPI=packages.reliably.com
ARG RELIABLY_SCOPE=
ARG RELIABLY_ACCOUNT=
ARG RELIABLY_PWD=

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc

WORKDIR /home/svc

RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential curl git libpq-dev gcc && \
    apt-get install -y python3.11 python3.11-dev python3-pip python3.11-venv && \
    python3 -m venv /home/svc/.venv && \
    echo "machine ${PYPI}" > /home/svc/.netrc  && \
    echo "login ${RELIABLY_ACCOUNT}" >> /home/svc/.netrc && \
    echo "password ${RELIABLY_PWD}" >> /home/svc/.netrc && \
    export NETRC=/home/svc/.netrc && \
    /home/svc/.venv/bin/pip install -U --disable-pip-version-check --prefer-binary --no-cache-dir --extra-index-url=https://${PYPI}/pypi reliably-app-${RELIABLY_SCOPE}[onpremise] && \
    chown --recursive svc:svc /home/svc && \
    apt-get remove -y build-essential git gcc && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

FROM ubuntu:rolling

RUN apt-get update && \
    apt-get install -y --no-install-recommends python3.11 python3.11-venv libpq5 && \
    apt-get clean && rm -rf /var/lib/apt/lists/* && \
    python3 -m venv /home/svc/.venv && \
    apt-get remove -y python3.11-venv && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc
COPY --from=build-venv --chown=svc:svc /home/svc/.venv /home/svc/.venv

WORKDIR /home/svc
COPY --chown=svc:svc ./entrypoint.sh entrypoint.sh
USER 1000
ENV PATH="/home/svc/.venv/bin:${PATH}"
ENV PYTHONPATH="/home/svc/.venv/lib"
ENV HOST "0.0.0.0"
ENV PORT 8090

ENTRYPOINT ["./entrypoint.sh"]
CMD ["reliably-server", "run", "--no-pid-file", "--env-file", "/home/svc/.env"]
