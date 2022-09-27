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
        <ConfirmDelete
          :id="experiment.id"
          type="an experiment"
          message="Deleting an experiment will also delete all associated executions."
          redirect="/experiments"
        />
      </template>
    </ModalWindow>
  </li>
</template>

<script setup lang="ts">
import { toRefs, ref, computed } from "vue";
import type { SimpleExperiment } from "@/types/experiments";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDelete from "@/components/_ui/ConfirmDelete.vue";
import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatus.vue";
import TrashIcon from "@/components/svg/TrashIcon.vue";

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

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};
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

  .deleteButton {
    visibility: hidden;
  }

  &:hover {
    .deleteButton {
      visibility: visible;
    }
  }
}
</style>
