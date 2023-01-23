<template>
  <LoadingPlaceholder v-if="isLoading" />
  <article class="executionView" v-else-if="exec !== undefined && exec.id">
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          {{ exec.id }}
        </h1>
      </div>
      <div
        v-if="status === 'running' || status === 'paused'"
        class="pageHeader__actions"
      >
        <button
          class="button button--destructiveLight"
          @click.prevent="displayStopExecution"
        >
          Stop execution
        </button>
        <a
        v-if="status === 'running'"
          class="button button--creative"
          @click.prevent="pauseExec"
        >
          Pause execution</a
        >
        <a
        v-if="status === 'paused'"
          class="button button--creative"
          @click.prevent="resumeExec"
        >
          Resume execution</a
        >
      </div>
      <div v-else class="pageHeader__actions">
        <button
          class="button button--destructiveLight"
          @click.prevent="displayDelete"
        >
          Delete execution
        </button>
        <a
          :href="`/plans/new/?exp=${exec.experiment_id}`"
          class="button button--creative"
        >
          Re-run experiment</a
        >
      </div>
    </header>
    <section class="executionInfo">
      <ExperimentStatus
        :status="status"
        :timestamp="exec.created_date.toString()"
      />
      <span class="executionInfo__creation">
        Execution created <TimeAgo :timestamp="exec.created_date" />, running
        experiment
        <a
          :href="`/experiments/view/?id=${exec.experiment_id}`"
          :title="exec.experiment_id"
        >
          {{ exec.result.experiment.title }}
        </a>
      </span>
    </section>
    <section class="executionSection executionSection--result">
      <h2>Result</h2>
      <dl>
        <div>
          <dt>Status</dt>
          <dd>{{ exec.result.status }}</dd>
        </div>
        <div>
          <dt>Deviated</dt>
          <dd>{{ exec.result.deviated ? "Yes" : "No" }}</dd>
        </div>
        <div>
          <dt>Start</dt>
          <dd>{{ humanReadableTime(exec.result.start, "short") }}</dd>
        </div>
        <div>
          <dt>End</dt>
          <dd>{{ humanReadableTime(exec.result.end, "short") }}</dd>
        </div>
        <div>
          <dt>Duration (seconds)</dt>
          <dd>{{ exec.result.duration }}</dd>
        </div>
      </dl>
    </section>
    <section class="executionSection executionSection--env">
      <h2>Environment</h2>
      <dl>
        <div>
          <dt>ChaosLib</dt>
          <dd>{{ exec.result["chaoslib-version"] }}</dd>
        </div>
        <div>
          <dt>Platform</dt>
          <dd :title="exec.result.platform">{{ platform }}</dd>
        </div>
        <div>
          <dt>Node</dt>
          <dd>{{ exec.result.node }}</dd>
        </div>
      </dl>
    </section>
    <section class="executionSection executionSection--timeline">
      <h2>Timeline</h2>
      <ExecutionTimeline :execution="exec" />
    </section>
    <section class="executionSection executionSection--ssh">
      <h2>Steady States</h2>
      <dl>
        <div>
          <dt>Before</dt>
          <dd>
            <JsonViewer
              :json="
                JSON.stringify(exec.result['steady_states'].before, null, 2)
              "
              :no-padding="true"
            />
          </dd>
        </div>
        <div>
          <dt>During</dt>
          <dd>
            <JsonViewer
              :json="
                JSON.stringify(exec.result['steady_states'].during, null, 2)
              "
              :no-padding="true"
            />
          </dd>
        </div>
        <div>
          <dt>After</dt>
          <dd>
            <JsonViewer
              :json="
                JSON.stringify(exec.result['steady_states'].after, null, 2)
              "
              :no-padding="true"
            />
          </dd>
        </div>
      </dl>
    </section>
    <section class="executionSection executionSection--run">
      <h2>Run</h2>
      <div v-for="(run, index) in exec.result.run" :key="index">
        <dl>
          <div>
            <dt>Status</dt>
            <dd>{{ run.status }}</dd>
          </div>
          <div>
            <dt>Duration (seconds)</dt>
            <dd>{{ run.duration }}</dd>
          </div>
          <div>
            <dt>Start</dt>
            <dd>{{ humanReadableTime(run.start, "short") }}</dd>
          </div>
          <div>
            <dt>End</dt>
            <dd>{{ humanReadableTime(run.end, "short") }}</dd>
          </div>
        </dl>
        <dl>
          <div>
            <dt>Output</dt>
            <dd>
              <JsonViewer
                :json="JSON.stringify(run.output, null, 2)"
                :no-padding="true"
              />
            </dd>
          </div>
          <div>
            <dt>Activity</dt>
            <dd>
              <JsonViewer
                :json="JSON.stringify(run.activity, null, 2)"
                :no-padding="true"
              />
            </dd>
          </div>
        </dl>
      </div>
    </section>
    <section class="executionSection executionSection--rollbacks">
      <h2>Rollbacks</h2>
      <div>
        <JsonViewer
          :json="JSON.stringify(exec.result.rollbacks, null, 2)"
          :no-padding="true"
        />
      </div>
    </section>
    <section class="executionSection executionSection--experiment">
      <header>
        <h2>Experiment</h2>
        <div>
          <a :href="`/experiments/view/?id=${exec.experiment_id}`">
            View details
          </a>
        </div>
      </header>
      <div>
        <JsonViewer
          :json="JSON.stringify(exec.result.experiment, null, 2)"
          :no-padding="true"
        />
      </div>
    </section>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Delete Execution</template>
      <template #content>
        <ConfirmDeleteExecution
          :id="exec.id"
          :exp="exec.id"
          @close="closeDelete"
        />
      </template>
    </ModalWindow>
    <ModalWindow
      v-if="isStopDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeStop"
    >
      <template #title>Stop Execution</template>
      <template #content>
        <ConfirmStopExecution
          :id="exec.id"
          :exp="exec.experiment_id!"
          @close="closeStop"
        />
      </template>
    </ModalWindow>
  </article>
  <NoData v-else message="We couldn't find an experiment with this ID." />
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";

import type { Execution } from "@/types/executions";

import { useStore } from "@nanostores/vue";
import { execution, pauseExecution, resumeExecution, fetchExecution } from "@/stores/executions";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import NoData from "@/components/_ui/NoData.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";
import JsonViewer from "@/components/_ui/JsonViewer.vue";
import ExperimentStatus from "@/components/experiments/ExperimentStatus.vue";
import ConfirmDeleteExecution from "@/components/executions/ConfirmDeleteExecution.vue";
import ConfirmStopExecution from "@/components/executions/ConfirmStopExecution.vue";
import ExecutionTimeline from "@/components/executions/ExecutionTimeline.vue";

import { shortenUuid, humanReadableTime } from "@/utils/strings";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const expId = ref<string | undefined>(undefined);
const exec = ref<Execution | undefined>(undefined);

const getCurrentParams = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("id")) {
    id.value = params.get("id")!;
  }
  if (params.has("exp")) {
    expId.value = params.get("exp")!;
  }
};

const getExecution = async () => {
  await fetchExecution(id.value!, expId.value!);
  exec.value = useStore(execution).value as Execution;
};

const setTitleTag = () => {
  let title = "Experiment · Reliably";
  if (exec.value !== undefined) {
    title = `${shortenUuid(exec.value.id)} Execution · Reliably`;
  }
  document.title = title;
};

const status = computed<string>(() => {
  if (exec.value!.user_state.current !== "finished") {
    console.log("status in view:", exec.value!.user_state.current);
    return exec.value!.user_state.current;
  } else if (exec.value!.result.deviated) {
    return "deviated";
  } else {
    return exec.value!.result.status;
  }
});

const platform = computed<string>(() => {
  let arr: string[] = exec.value?.result.platform.split("-");
  return arr[0];
});

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};

const isStopDisplayed = ref<boolean>(false);
function displayStopExecution(): void {
  isStopDisplayed.value = true;
}
function closeStop(): void {
  isStopDisplayed.value = false;
}

function pauseExec(): void {
  pauseExecution(exec.value!.id, exec.value!.experiment_id!);
}

function resumeExec(): void {
  resumeExecution(exec.value!.id, exec.value!.experiment_id!);
}

onMounted(async () => {
  isLoading.value = true;
  getCurrentParams();
  await getExecution();
  setTitleTag();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.executionView {
  .executionInfo {
    margin-bottom: var(--space-large);
  }
  .executionSection {
    > div,
    > dl {
      padding: var(--space-small);

      background-color: var(--section-background);
      border-radius: var(--border-radius-s);
    }

    dl {
      display: flex;
      gap: var(--space-medium);

      > div {
        flex: 1;
      }

      > div + div {
        padding-left: var(--space-small);

        border-left: 1px solid var(--section-separator-color);
      }

      dt {
        color: var(--text-color-dim);
        font-size: 1.4rem;
        text-transform: uppercase;
      }
    }

    &--ssh {
      dl {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
      }
    }

    &--run {
      dl:last-child {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }
    }

    &--experiment {
      header {
        display: flex;
        align-items: baseline;
        gap: var(--space-small);
      }
    }
  }
}
</style>
