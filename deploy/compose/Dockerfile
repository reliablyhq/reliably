FROM ubuntu:rolling AS build-backend

ARG DEBIAN_FRONTEND=noninteractive

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc

WORKDIR /home/svc

COPY ./backend/pyproject.toml ./backend/pdm.lock ./backend/README.md /home/svc/
COPY ./backend/app/ /home/svc/app
RUN apt-get update && \
    apt-get install -y --no-install-recommends build-essential curl libpq-dev gcc && \
    apt-get install -y python3.11 python3.11-dev python3-pip python3.11-venv && \
    curl -sSL https://raw.githubusercontent.com/pdm-project/pdm/main/install-pdm.py | python3 - && \
    export PATH=/root/.local/bin:$PATH && \
    pdm config python.use_venv true && \
    pdm install -v --prod -G prod --no-lock --no-editable && \
    chown --recursive svc:svc /home/svc && \
    apt-get remove -y build-essential gcc && \
    apt-get clean && rm -rf /var/lib/apt/lists/*



FROM node:18-bullseye-slim as build-frontend

WORKDIR /usr/src/app
COPY ./frontend/package*.json ./
RUN npm install

COPY ./frontend/ .
RUN npm run build



FROM ubuntu:rolling

LABEL org.opencontainers.image.authors="Sylvain Hellegouarch <sylvain@reliably.com>"
LABEL org.opencontainers.image.vendor="Reliably"
LABEL org.opencontainers.image.url="https://reliably.com"
LABEL org.opencontainers.image.source="https://gtihub.com/reliablyhq/reliably/backend/Dockerfile"

RUN apt-get update && \
    apt-get install -y --no-install-recommends python3.11 libpq5 && \
    apt-get clean && rm -rf /var/lib/apt/lists/*

RUN groupadd -g 1001 svc && useradd -r -u 1001 -g svc svc
COPY --from=build-backend --chown=svc:svc /home/svc/.venv /home/svc/.venv
COPY --from=build-frontend --chown=svc:svc /usr/src/app/dist /home/svc/www

WORKDIR /home/svc
COPY --chown=svc:svc ./deploy/compose/entrypoint.sh entrypoint.sh
USER 1001
ENV PATH="/home/svc/.venv/bin:${PATH}"
ENV PYTHONPATH="/home/svc/.venv/lib"
ENV PORT 8090

ENTRYPOINT ["./entrypoint.sh"]
CMD ["uvicorn", "--ws", "none", "--host", "0.0.0.0", "--no-server-header", "--proxy-headers", "--forwarded-allow-ips", "*", "app.main:app"]
