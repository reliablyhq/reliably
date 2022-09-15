FROM python:3-slim-bullseye AS build-venv

ARG DEBIAN_FRONTEND=noninteractive
ARG CTK_VERSION

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc

COPY requirements/base.txt requirements/base.txt
COPY requirements/migration.txt requirements/migration.txt
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential libpq-dev gcc && \
    python3 -m venv /home/svc/.venv && \
    /home/svc/.venv/bin/pip install --no-cache-dir -q -U --disable-pip-version-check --prefer-binary pip && \
    /home/svc/.venv/bin/pip install --no-cache-dir -q --prefer-binary setuptools wheel && \
    /home/svc/.venv/bin/pip install --no-cache-dir -U --prefer-binary -r requirements/migration.txt && \
    chown --recursive svc:svc /home/svc && \
    apt-get remove -y build-essential gcc && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

FROM python:3-slim-bullseye

LABEL org.opencontainers.image.authors="Sylvain Hellegouarch <sylvain@reliably.com>"
LABEL org.opencontainers.image.vendor="Reliably"
LABEL org.opencontainers.image.url="https://reliably.com"
LABEL org.opencontainers.image.source="https://gtihub.com/reliablyhq/reliably/backend/Dockerfile"

RUN apt-get update && \
    apt-get install -y --no-install-recommends libpq5 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc
COPY --from=build-venv --chown=svc:svc /home/svc /home/svc/

WORKDIR /home/svc
COPY app app
COPY migrations migrations
RUN chown -R 1001:svc /home/svc
USER 1001
ENV PATH="/home/svc/.venv/bin:${PATH}"

WORKDIR /home/svc/migrations
RUN touch .env
ENTRYPOINT ["alembic"]
CMD ["upgrade", "head"]