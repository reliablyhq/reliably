#!/bin/bash 
echo "Preparing environment for customer "$npm_config_customer"..."
cp ../customers/${npm_config_customer}/.env.frontend .env
echo "Environment for customer "$npm_config_customer" ready!"