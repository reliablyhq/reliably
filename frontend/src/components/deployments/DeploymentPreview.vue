<template>
  <li class="deploymentPreview tableList__row">
    <div
      class="tableList__cell tableList__cell--center deploymentPreview__icon"
    >
      <span
        v-if="deployment.definition.type === 'github'"
        title="GitHub Deployment"
      >
        <GithubLogo />
      </span>
    </div>
    <div class="tableList__cell deploymentPreview__name">
      <a :href="`/deployments/view?id=${deployment.id}`">
        {{ deployment.name }}
      </a>
      <small>Created <TimeAgo :timestamp="deployment.created_date!" /></small>
    </div>
    <div class="tableList__cell deploymentPreview__repo">
      <a
        :href="deployment.definition.repo"
        target="_blank"
        rel="noreferer noopener"
      >
        {{ repository.organization }}/<strong>
          {{ repository.repository }}
        </strong>
      </a>
      <small>Environment: {{ deployment.definition.name }}</small>
    </div>
    <div class="tableList__cell deploymentPreview__user">
      <span>{{ deployment.definition.username }}</span>
    </div>
  </li>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import type { Deployment } from "@/types/deployments";
import type { Repository } from "@/types/ui-types";

import GithubLogo from "@/components/svg/GithubLogo.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";

import { urlToRepository } from "@/utils/strings";

const props = defineProps<{
  deployment: Deployment;
}>();
const { deployment } = toRefs(props);

const repository = computed<Repository>(() => {
  return urlToRepository(deployment.value.definition.repo);
});
</script>

<style lang="scss" scoped>
.deploymentPreview {
  > .tableList__cell {
    small {
      display: block;

      color: var(--text-color-dim);
      font-size: 1.4rem;
    }
  }

  &__icon {
    width: 4rem;
    svg {
      width: 2.4rem;
    }
  }

  &__name,
  &__repo {
    a {
      text-decoration: none;

      &:hover {
        color: var(--accentColorSecondary);
      }
    }
  }

  &__name {
    a {
      font-size: 1.8rem;
      font-weight: 700;
    }
  }

  &__user {
    vertical-align: top;
  }
}
</style>
