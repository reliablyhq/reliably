<template>
  <li class="experimentPreview tableList__row">
    <div class="tableList__cell tableList__cell--center">
      <ExperimentMiniStatus
        :status="statusRandomizer"
        :timestamp="reliablyData.lastExecution.toString()"
      />
    </div>
    <div class="experimentPreview__meta tableList__cell">
      <div class="experimentPreview__name">
        <a :href="`/experiments/view?id=${experiment.id}`">
          {{ experiment.title }}
        </a>
      </div>
      <div class="experimentPreview__info">
        #{{ experiment.id }} created
        <TimeAgo :timestamp="reliablyData.createdAt.toString()" /> by
        {{ reliablyData.createdBy }}
      </div>
    </div>
    <div class="tableList__cell">
      <TimeAgo :timestamp="reliablyData.lastExecution.toString()" />
    </div>
  </li>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import type {
  Experiment,
  ExperimentReliablyExtension,
} from "@/types/experiments";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatus.vue";

const props = defineProps<{
  experiment: Experiment;
}>();
const { experiment } = toRefs(props);

const reliablyData = computed<ExperimentReliablyExtension>(() => {
  const data = experiment.value.extensions.find((ext) => {
    return ext.name === "reliably";
  });
  return data as unknown as ExperimentReliablyExtension;
});

// This is used to make the data look more realistic,
// but will go when we use real data.
const statusRandomizer = computed<string>(() => {
  const statuses = reliablyData.value.lastStatuses;
  return statuses[Math.floor(Math.random() * statuses.length)];
});
</script>

<style lang="scss" scoped>
.experimentPreview {
  &__name {
    a {
      // font-size: 1.8rem;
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
