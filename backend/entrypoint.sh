#!/bin/bash
set -e
export UVICORN_PORT=${PORT}
exec "$@"