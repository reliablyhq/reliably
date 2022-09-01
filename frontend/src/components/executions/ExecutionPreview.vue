<template>
  <li class="executionPreview tableList__row">
    <div class="tableList__cell tableList__cell--center">
      <ExperimentMiniStatus
        :status="execution.result"
        :timestamp="execution.createdAt.toString()"
      />
    </div>
    <div class="executionPreview__meta tableList__cell">
      <div class="executionPreview__info">
        <a :href="`/executions/view?id=${execution.id}`">
          #{{ execution.id }} <span>{{ execution.experimentName }}</span>
        </a>
      </div>
      <div class="executionPreview__exp">
        <a :href="`/experiments/view?id=${fakeExperimentId}`">
          View experiment
        </a>
      </div>
    </div>
    <div class="tableList__cell">
      <TimeAgo :timestamp="execution.createdAt.toString()" />
    </div>
  </li>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import type { Execution } from "@/types/executions";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatus.vue";

const props = defineProps<{
  execution: Execution;
}>();
const { execution } = toRefs(props);

const fakeExperimentId = computed<string>(() => {
  let rand = Math.random() * 6;
  rand = Math.floor(rand);
  return rand.toString();
});
</script>

<style lang="scss" scoped>
.executionPreview {
  &__meta {
    a {
      // font-size: 1.8rem;

      text-decoration: none;

      &:hover {
        color: var(--accentColorSecondary);
      }
    }
  }

  &__info {
    a {
      color: var(--text-color-bright);
      font-weight: 700;

      span {
        font-weight: 500;

        &:not(:hover) {
          color: var(--text-color-dim);
        }
      }
    }
  }

  &__id {
    a {
      font-weight: 700;
    }
  }

  &__exp {
    a {
      color: var(--text-color);
      font-size: 1.2rem;
    }
  }
}
</style>
