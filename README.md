# Reliably Mono-repo

## Overview

This repo contains the frontend, backend, and infrastructure required to run Reliably. It uses Github Environments to define the required project to be deployed, which is created from scratch automatically with Terraform. There are two main environments: staging and production. If you need to deploy an additional environment for individual development, or for a client that requires single-tenant infrastructure, you can follow instructions below. 

## New Project Creation

In order to include an additional environment deployment (dev env, single-tenant, etc.) in the CI/CD pipeline, follow these steps:

1. Create a (GH Environment)[https://docs.github.com/en/actions/deployment/targeting-different-environments/using-environments-for-deployment] with the variables required. Currently, value required is: `RELIABLY_PROJECT_ID`, but make sure to check the other environments in case other values have been added. Make sure you do not name the project ID the same as an existing Reliably project ID to avoid conflicts. 
2. Copy the file (staging-deploy-main.yaml)[github/workflows/staging-deploy-main.yaml] into the same folder and change `staging` in the file name for your environment's name. Then, within the file:
    - Edit the `on` section to define when you would like this to be deployed.
    - Then, edit the variables to point to the GH Environment you created and define the domain/subdomain you will need (`PROJECT_ENV`, `DOMAIN`).
    - Note: you may hard code `PROJECT_ENV` just like `DOMAIN`, but you might not want your project name in the code and bear in mind GH Environments also support certain branch restrictions that may be leveraged in future.
3. Copy the file you just created into the same workflows directory, and name it: `[ENVNAME]-deploy-backend.yaml`. Update the variables the same as in step 2.
4. Test that your environment is deploying by pushing a scenario as defined in your `on` section. Bear in mind, this repo uses GH's reusable workflows, so the file you created references another file with the actual deployment code (no need to change this underlying file). Your environment's deployment will stay up to date with this underlying workflow.
5. If the behavior for deployment defined in your new `on` clause of your YAML workflow is exactly the same in the backend and main files, then you can merge these as two steps of a single workflow file.

### Additional Notes

- If upon first deployment of a new project, there are reported issues with Google APIs, these may not have propagated yet. A simple re-run of failed jobs on the GH pipeline should work. There is a `depends_on` clause that helps prevent this, however, it is worth noting.
- If too many single-tenant clients are being created and it's making the workflow files hard to manage, another approach to deploying these will likely be required.

## Deployment

### Release SaaS to production

```
git checkout prod-services && git pull --rebase origin main && git push
```

### Release to customers (on-premise)

Release an existing X.Y.Z-tagged version and make it downloadable to on-premise customers

```
git checkout customers && git pull --rebase origin main && git tag X.Y.Z -m "Release X.Y.Z" && git push origin X.Y.Z
```