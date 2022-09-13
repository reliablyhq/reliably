<template>
  <LoadingPlaceholder v-if="isLoading" />
  <article class="deploymentView" v-else-if="deploy !== undefined && deploy.id">
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          {{ deploy.name }} <small>{{ shortenUuid(deploy.id) }}</small>
        </h1>
      </div>
      <div class="pageHeader__actions">
        <a
          v-for="action in actions"
          :href="action.to"
          class="button button--primary"
        >
          {{ action.label }}
        </a>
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
      Created <TimeAgo :timestamp="deploy.created_date!" /> for repository
      {{ repository?.organization }}/<strong>{{
        repository?.repository
      }}</strong>
      using environment <strong>{{ deploy.definition.name }}</strong>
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
  </article>
  <NoData v-else message="We couldn't find a deployment with this ID." />
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { shortenUuid, urlToRepository } from "@/utils/strings";
import type { Deployment } from "@/types/deployments";
import type { PageHeaderAction, Repository } from "@/types/ui-types";

import { deployment, fetchDeployment } from "@/stores/deployments";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";

import TimeAgo from "@/components/_ui/TimeAgo.vue";

import GithubLogo from "@/components/svg/GithubLogo.vue";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const deploy = ref<Deployment | undefined>(undefined);
const actions: PageHeaderAction[] = [
  {
    to: "/deployments/new",
    label: "New Deployment",
  },
];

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

onMounted(async () => {
  isLoading.value = true;
  getCurrentId();
  await getDeployment();
  repository.value = urlToRepository(deploy.value?.definition.repo!);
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
