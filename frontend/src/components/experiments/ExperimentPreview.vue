<template>
  <li class="experimentPreview tableList__row">
    <div
      class="tableList__cell tableList__cell--center tableList__cell--status"
    >
      <ExperimentMiniStatus :status="lastStatus" :timestamp="lastExecution" />
    </div>
    <div
      class="experimentPreview__score tableList__cell tableList__cell--center"
    >
      <ExperimentScoreBox :score="score.score" :mini="true" />
    </div>
    <div class="experimentPreview__meta tableList__cell">
      <div class="experimentPreview__name">
        <a :href="`/experiments/view/?id=${experiment.id}`">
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
      <DeleteButton @click.prevent="displayDelete" />
    </div>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Delete Experiment</template>
      <template #content>
        <ConfirmDeleteExperiment
          :id="experiment.id"
          :in-place="true"
          :page="page"
          @close="closeDelete"
        />
      </template>
    </ModalWindow>
  </li>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, onMounted } from "vue";
import type { SimpleExperiment, ExperimentScore } from "@/types/experiments";

import { useStore } from "@nanostores/vue";
import { experimentScore, fetchExperimentScore } from "@/stores/experiments";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ExperimentScoreBox from "@/components/experiments/ExperimentScore.vue";
import ConfirmDeleteExperiment from "@/components/experiments/ConfirmDeleteExperiment.vue";
import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatus.vue";
import DeleteButton from "@/components/_ui/DeleteButton.vue";

const props = defineProps<{
  experiment: SimpleExperiment;
  page: number;
}>();
const { experiment, page } = toRefs(props);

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

const score = ref<ExperimentScore>({
  exp_id: null,
  score: null,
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

onMounted(async () => {
  const storedScore = useStore(experimentScore);
  if (storedScore.value.exp_id === experiment.value.id) {
    score.value = storedScore.value;
  } else {
    await fetchExperimentScore(experiment.value.id);
    score.value = storedScore.value;
  }
});
</script>

<style lang="scss" scoped>
.experimentPreview {
  &__score {
    width: 4.6rem;
  }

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
