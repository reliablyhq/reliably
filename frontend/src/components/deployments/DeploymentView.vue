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
      <span
        class="deploymentInfo__icon"
        title="GitHub Deployment"
        v-if="deploy.definition.type === 'github'"
      >
        <GithubLogo />
      </span>
      <span
        class="deploymentInfo__icon"
        title="Reliably Deployment"
        v-else-if="deploy.definition.type === 'reliably_cloud'"
      >
        <ReliablyLogo />
      </span>
      <span
        class="deploymentInfo__icon"
        title="Reliably CLI Deployment"
        v-else-if="deploy.definition.type === 'reliably_cli'"
      >
        <ReliablyLogo />
      </span>
      <span
        class="deploymentInfo__icon"
        title="Docker Deployment"
        v-else-if="deploy.definition.type === 'docker'"
      >
        <DockerLogo />
      </span>
      Created <TimeAgo :timestamp="deploy.created_date" />
      <span v-if="deploy.definition.type === 'github'">
        for repository {{ repository?.organization }}/<strong>{{
          repository?.repository
        }}</strong>
        using environment
        <strong>{{
          (deploy.definition as GitHubDeploymentDefinition).name
        }}</strong></span
      >
      <span v-else-if="deploy.definition.type === 'container'">
        for image
        <strong>{{
          (deploy.definition as ContainerDeploymentDefinition).image
        }}</strong>
      </span>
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
    &__icon {
      vertical-align: -0.3rem;
      svg {
        height: 2.4rem;
      }
    }

    &__creation {
      margin-left: var(--space-small);

      color: var(--text-color-dim);
    }

    &__creator {
      font-weight: 500;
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
