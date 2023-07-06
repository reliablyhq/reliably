<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <article class="deploymentView" v-else-if="deploy !== undefined && deploy.id">
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          {{ deploy.name }} <small>{{ shortenUuid(deploy.id) }}</small>
        </h1>
      </div>
      <div class="pageHeader__actions">
        <button
          class="button button--destructiveLight"
          @click.prevent="displayDelete"
        >
          Delete deployment
        </button>
        <a href="/deployments/new/" class="button button--creative"
          >New deployment</a
        >
      </div>
    </header>
    <section class="deploymentInfo">
      <dl>
        <div
          class="deploymentInfo__type"
          :class="`deploymentInfo__type--${deploy.definition.type}`"
        >
          <dt>Type</dt>
          <dd v-if="deploy.definition.type === 'github'">
            <GithubLogo /> GitHub
          </dd>
          <dd v-else-if="deploy.definition.type === 'reliably_cloud'">
            <ReliablyLogo /> Reliably Cloud
          </dd>
          <dd v-else-if="deploy.definition.type === 'reliably_cli'">
            <ReliablyLogo /> Reliably CLI
          </dd>
          <dd v-else-if="deploy.definition.type === 'container'">
            <DockerLogo /> Docker
          </dd>
          <dd v-else-if="deploy.definition.type === 'k8s_job'">
            <KubernetesLogo /> Kubernetes
          </dd>
        </div>
        <div v-if="deploy.definition.type === 'github'">
          <dt>Repository</dt>
          <dd>
            {{ repository?.organization }}/<strong>{{
              repository?.repository
            }}</strong>
          </dd>
        </div>
        <div v-if="deploy.definition.type === 'github'">
          <dt>Environment</dt>
          <dd>{{ (deploy.definition as GitHubDeploymentDefinition).name }}</dd>
        </div>
        <div v-if="deploy.definition.type === 'container'">
          <dt>Image</dt>
          <dd>
            {{ (deploy.definition as ContainerDeploymentDefinition).image }}
          </dd>
        </div>
        <div v-if="deploy.definition.type === 'k8s_job'">
          <dt>Namespace</dt>
          <dd>
            {{
              (deploy.definition as KubernetesDeploymentDefinition).namespace
            }}
          </dd>
        </div>
        <div v-if="deploy.definition.type === 'k8s_job'">
          <dt>Image</dt>
          <dd
            v-if="(deploy.definition as KubernetesDeploymentDefinition).image"
          >
            {{ (deploy.definition as KubernetesDeploymentDefinition).image }}
          </dd>
          <dd v-else>-</dd>
        </div>
        <div v-if="deploy.definition.type === 'k8s_job'">
          <dt>Use default manifest</dt>
          <dd
            v-if="(deploy.definition as KubernetesDeploymentDefinition).use_default_manifest"
          >
            Yes
          </dd>
          <dd v-else>No</dd>
        </div>
        <div v-if="deploy.definition.type === 'k8s_job'">
          <dt>Use in-cluster credentials</dt>
          <dd
            v-if="(deploy.definition as KubernetesDeploymentDefinition).use_in_cluster_credentials"
          >
            Yes
          </dd>
          <dd v-else>No</dd>
        </div>
        <div>
          <dt>Created</dt>
          <dd>
            <TimeAgo :timestamp="deploy.created_date" />
          </dd>
        </div>
      </dl>
    </section>
    <section class="deploymentHelp">
      <a
        href="https://reliably.com/docs"
        rel="noopener noreferer"
        target="_blank"
      >
        Read the docs
      </a>
      to learn how to use this deployment to securely run Chaos Toolkit
      experiments on your environment from the web.
    </section>
    <section class="deploymentPlans">
      <DeploymentPlans :deploymentId="deploy.id" />
    </section>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Delete Deployment</template>
      <template #content>
        <ConfirmDeleteDeployment :id="deploy.id" @close="closeDelete" />
      </template>
    </ModalWindow>
  </article>
  <NoData v-else message="We couldn't find a deployment with this ID." />
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { shortenUuid, urlToRepository } from "@/utils/strings";
import type {
  Deployment,
  GitHubDeploymentDefinition,
  ContainerDeploymentDefinition,
  KubernetesDeploymentDefinition,
} from "@/types/deployments";
import type { Repository } from "@/types/ui-types";

import { deployment, fetchDeployment } from "@/stores/deployments";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDeleteDeployment from "@/components/deployments/ConfirmDeleteDeployment.vue";
import DeploymentPlans from "@/components/plans/DeploymentPlans.vue";

import GithubLogo from "@/components/svg/GithubLogo.vue";
import ReliablyLogo from "@/components/svg/ReliablyRLogo.vue";
import DockerLogo from "@/components/svg/DockerLogo.vue";
import KubernetesLogo from "@/components/svg/KubernetesLogo.vue";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const deploy = ref<Deployment | undefined>(undefined);

const getCurrentId = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("id")) {
    id.value = params.get("id")!;
  }
};

const getDeployment = async () => {
  await fetchDeployment(id.value!);
  deploy.value = deployment.get() as Deployment;
};

const repository = ref<Repository | null>(null);

const setMetaData = () => {
  let title = "Deployment · Reliably";
  let description = "View your Reliably deployment details";
  if (deploy.value !== undefined) {
    title = `${deploy.value.name} · Reliably`;
  }
  document.title = title;
  const meta: HTMLElement | null = document.querySelector(
    "meta[name='description']"
  );
  if (meta instanceof HTMLMetaElement) {
    meta.content = description;
  }
};

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentId();
  await getDeployment();
  if (deploy.value?.definition.type === "github") {
    repository.value = urlToRepository(
      (deploy.value?.definition as GitHubDeploymentDefinition).repo!
    );
  }
  setMetaData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.deploymentView {
  .deploymentInfo {
    dl {
      display: flex;
      margin: 0;
      padding: var(--space-small);

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);

      > div {
        flex: 1 0 auto;
        padding-right: var(--space-small);
      }

      > div + div {
        padding-left: var(--space-small);

        border-left: 1px solid var(--section-separator-color);
      }

      dt {
        color: var(--text-color-dim);
        font-size: 1.4rem;
        text-transform: uppercase;
      }

      dd {
        svg {
          height: 2.4rem;

          vertical-align: -0.6rem;
        }
      }
    }

    &__type {
      &--k8s_job {
        svg {
          color: hsl(220, 72%, 53%);
        }
      }
    }
  }

  > section + section {
    margin-top: var(--space-large);
  }

  .experimentMeta {
    display: grid;
    grid-template-columns: 1fr 2fr;
    gap: var(--space-medium);

    padding: var(--space-small);

    background-color: var(--section-background);
    border-radius: var(--border-radius-s);

    .experimentSsh {
      h2 {
        margin-top: 0;
      }

      &__title {
        font-size: 1.8rem;
        font-weight: 500;
      }

      &__label {
        color: var(--text-color-dim);
        font-size: 1.4rem;
        text-transform: uppercase;
      }
    }
  }
}
</style>
