<template>
  <li class="executionPreview tableList__row">
    <div class="tableList__cell tableList__cell--small">
      <ExperimentMiniStatus
        :status="computedStatus"
        :timestamp="execution.created_date.toString()"
      />
    </div>
    <div class="executionPreview__meta tableList__cell">
      <div class="executionPreview__info">
        <a
          :href="`/executions/view?id=${execution.id}&exp=${execution.experiment_id}`"
        >
          {{ execution.id }}
        </a>
      </div>
    </div>
    <div class="tableList__cell">
      <TimeAgo :timestamp="execution.created_date.toString()" />
    </div>
  </li>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import type { Execution } from "@/types/executions";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatus.vue";
import { experiment } from "@/stores/experiments";

const props = defineProps<{
  execution: Execution;
}>();
const { execution } = toRefs(props);

const computedStatus = computed<string>(() => {
  if (execution.value.result.deviated) {
    return "Deviated";
  } else {
    return execution.value.result.status;
  }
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
      color: var(--text-color);
    }
  }
}
</style>
