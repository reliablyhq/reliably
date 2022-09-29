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
    <div class="tableList__cell tableList__cell--small">
      <button
        @click.prevent="displayDelete"
        class="deleteButton button button--iconDanger hasTooltip hasTooltip--bottom-center"
        aria-label="Delete"
        label="Delete"
      >
        <TrashIcon />
      </button>
    </div>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Delete Experiment</template>
      <template #content>
        <ConfirmDeleteExecution
          :id="execution.id"
          :exp="execution.experiment_id!"
          :inPlace="true"
        />
      </template>
    </ModalWindow>
  </li>
</template>

<script setup lang="ts">
import { toRefs, computed, ref } from "vue";
import type { Execution } from "@/types/executions";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatus.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDeleteExecution from "@/components/executions/ConfirmDeleteExecution.vue";
import TrashIcon from "@/components/svg/TrashIcon.vue";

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

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};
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
