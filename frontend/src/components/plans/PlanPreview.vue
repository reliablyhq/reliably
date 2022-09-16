<template>
  <li class="planPreview tableList__row">
    <div class="tableList__cell planPreview__meta">
      <a :href="`/plans/view?id=${plan.id}`">
        {{ shortenUuid(plan.id) }}
      </a>
      <small>Created <TimeAgo :timestamp="plan.created_date!" /></small>
    </div>
    <div class="tableList__cell planPreview__exp">
      <template v-if="experiments.length > 1">
        {{ displayedExperimentName }} + {{ experiments.length - 1 }} others
      </template>
      <template v-else>
        {{ displayedExperimentName }}
      </template>
    </div>
    <div class="tableList__cell planPreview__env">
      <span
        ><GithubLogo
          v-if="plan.definition.environment.type === 'github'"
          title="GitHub Environment"
        />
        {{ plan.definition.environment.name }}
      </span>
      <small
        >Deployment:
        <a
          :href="`/deployments/view?id=${plan.definition.deployment.deployment_id}`"
          >{{ displayedDeploymentName }}</a
        ></small
      >
    </div>
    <div class="tableList__cell planPreview__schedule">
      {{ plan.definition.schedule.type }}
    </div>
  </li>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, onMounted } from "vue";

import type { Plan } from "@/types/plans";
import type { Experiment } from "@/types/experiments";
import type { Deployment } from "@/types/deployments";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import GithubLogo from "@/components/svg/GithubLogo.vue";
import { shortenUuid } from "@/utils/strings";

import { experiment, fetchExperiment } from "@/stores/experiments";
import { deployment, fetchDeployment } from "@/stores/deployments";

const props = defineProps<{
  plan: Plan;
}>();
const { plan } = toRefs(props);

const experiments = computed<string[]>(() => {
  return plan.value.definition.experiments;
});
const exp = ref<Experiment | null>(null);
const displayedExperimentName = ref<string>("");
const getExperiment = async () => {
  await fetchExperiment(experiments.value[0]);
  exp.value = experiment.get();
  displayedExperimentName.value =
    exp.value === null ? shortenUuid(experiments.value[0]) : exp.value.title;
};

// const displayedExperimentName = computed<string>(() => {
//   if (exp.value === null) {
//     return experiments.value[0];
//   } else {
//     return exp.value.title;
//   }
// });

const dep = ref<Deployment | null>(null);
const displayedDeploymentName = ref<string>("");
const getDeployment = async () => {
  await fetchDeployment(plan.value.definition.deployment.deployment_id);
  dep.value = deployment.get();
  displayedDeploymentName.value =
    dep.value === null
      ? shortenUuid(plan.value.definition.deployment.deployment_id)
      : dep.value.name;
};

onMounted(async () => {
  await getExperiment();
  await getDeployment();
});
</script>

<style lang="scss" scoped>
.planPreview {
  > .tableList__cell {
    small {
      display: block;

      color: var(--text-color-dim);
      font-size: 1.4rem;
    }
  }

  &__meta {
    a {
      font-size: 1.8rem;
      font-weight: 700;
      text-decoration: none;

      &:hover {
        color: var(--accentColorSecondary);
      }
    }
  }

  &__env {
    > span {
      display: flex;
      align-items: center;
      gap: 0.6rem;

      svg {
        height: 1.6rem;
      }
    }

    a {
      color: inherit;

      &:hover {
        color: var(--accentColorSecondary);
      }
    }
  }
}
</style>
