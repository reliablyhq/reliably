<template>
  <li class="executionPreview tableList__row">
    <div
      class="tableList__cell tableList__cell--center tableList__cell--status"
    >
      <ExperimentMiniStatus :status="statusObject" />
    </div>
    <div class="executionPreview__meta tableList__cell">
      <div class="executionPreview__info">
        <a
          :href="`/executions/view/?id=${execution.id}&exp=${execution.experiment_id}`"
        >
          {{ execution.id }}
        </a>
      </div>
      <div class="executionPreview__exp">
        <a :href="`/experiments/view/?id=${execution.experiment_id}`">
          View experiment
          <strong v-if="execution.result.experiment !== undefined">{{
            execution.result.experiment.title
          }}</strong>
        </a>
      </div>
    </div>
    <div class="tableList__cell tableList__cell--middle">
      <TimeAgo
        :timestamp="execution.created_date.toString()"
        :key="timestampRefresher"
      />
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
        <ConfirmDeleteExecution
          :id="execution.id"
          :exp="execution.experiment_id!"
          :page="page"
          :in-place="true"
          @close="closeDelete"
        />
      </template>
    </ModalWindow>
  </li>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, watch } from "vue";
import type { Execution, ExecutionRollback } from "@/types/executions";
import type { ExperimentUiStatus } from "@/types/ui-types";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDeleteExecution from "@/components/executions/ConfirmDeleteExecution.vue";
// import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatus.vue";
import ExperimentMiniStatus from "@/components/experiments/ExperimentMiniStatusV2.vue";
import DeleteButton from "@/components/_ui/DeleteButton.vue";
import { startsWith } from "lodash-es";

const props = defineProps<{
  execution: Execution;
  page?: number;
  refresher?: number;
}>();
const { execution, page, refresher } = toRefs(props);

// const status = computed<string>(() => {
//   if (execution.value!.user_state) {
//     if (execution.value!.user_state.current !== "finished") {
//       return execution.value!.user_state.current;
//     } else if (execution.value.result.deviated) {
//       return "deviated";
//     }
//   } else {
//     return execution.value.result.status;
//   }
// });

const statusObject = computed<ExperimentUiStatus>(() => {
  const state = execution.value.user_state;
  if (state === null) {
    return { label: "Not run yet", type: "unknown" };
  } else if (state.current === "finished") {
    if (state.status === "completed") {
      if (state.deviated) {
        return { label: "Deviated", type: "ko" };
      } else if (
        execution.value.result["steady_states"].before["steady_state_met"] ===
        false
      ) {
        return { label: "Initial system condition not met", type: "ko" };
      } else if (execution.value.result.rollbacks.length) {
        const didRollbacksSucceed: boolean = (
          execution.value.result.rollbacks as ExecutionRollback[]
        ).every((r) => {
          return r.status === "succeeded";
        });
        if (didRollbacksSucceed) {
          return { label: "Completed", type: "ok" };
        } else {
          return { label: "Rollbacks failed", type: "ko" };
        }
      } else {
        return { label: "Completed", type: "ok" };
      }
    } else {
      if (state.status) {
        if (state.status === "failed") {
          return { label: "Failed", type: "ko" };
        } else {
          return { label: state.status, type: "warning" };
        }
      } else {
        return { label: "Unknown", type: "unknown" };
      }
    }
  } else {
    return { label: state.current, type: null };
  }
});

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};

const timestampRefresher = computed<number>(() => {
  if (refresher && refresher.value !== undefined) {
    return refresher.value;
  } else {
    return 0;
  }
});
</script>

<style lang="scss" scoped>
.executionPreview {
  &__meta {
    a {
      font-size: 1.8rem;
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
