<template>
  <li class="experimentPreview tableList__row">
    <div class="tableList__cell tableList__cell--center">
      <ExperimentMiniStatus :status="lastStatus" :timestamp="lastExecution" />
    </div>
    <div class="experimentPreview__meta tableList__cell">
      <div class="experimentPreview__name">
        <a :href="`/experiments/view?id=${experiment.id}`">
          {{ experiment.title }}
        </a>
      </div>
      <div class="experimentPreview__info">
        #{{ experiment.id }} created
        <TimeAgo :timestamp="experiment.created_date" />
        <span v-if="experiment.created_by">by {{ experiment.created_by }}</span>
      </div>
    </div>
    <div class="tableList__cell">
      <TimeAgo v-if="lastExecution" :timestamp="lastExecution" />
    </div>
  </li>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import type { SimpleExperiment } from "@/types/experiments";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatus.vue";

const props = defineProps<{
  experiment: SimpleExperiment;
}>();
const { experiment } = toRefs(props);

const lastStatus = computed<string>(() => {
  if (
    experiment.value.last_statuses !== undefined &&
    experiment.value.last_statuses.length
  ) {
    return experiment.value.last_statuses[0];
  } else {
    return "unknown";
  }
});

const lastExecution = computed<string | null>(() => {
  if (experiment.value.last_execution) {
    return experiment.value.last_execution.toString();
  } else {
    return null;
  }
});
</script>

<style lang="scss" scoped>
.experimentPreview {
  &__name {
    a {
      font-size: 1.8rem;
      font-weight: 700;

      text-decoration: none;

      &:hover {
        color: var(--accentColorSecondary);
      }
    }
  }

  &__info {
    color: var(--text-color-dim);
    font-size: 1.2rem;
  }
}
</style>
