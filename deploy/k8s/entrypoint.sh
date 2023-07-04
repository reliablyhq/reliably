#!/bin/bash
set -e
export RELIABLY_APP_HOST=${HOST}
export RELIABLY_APP_PORT=${PORT}
exec "$@"