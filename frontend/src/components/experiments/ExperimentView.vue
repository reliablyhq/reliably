<template>
  <LoadingPlaceholder v-if="isLoading" />
  <article class="experimentView" v-else-if="exp !== undefined && exp.id">
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          {{ exp.title }} <small>{{ shortenUuid(exp.uuid) }}</small>
        </h1>
        <p class="pageHeader__description">{{ exp.description }}</p>
      </div>
      <div class="pageHeader__actions">
        <a
          v-for="action in actions"
          :href="action.to"
          class="button button--primary"
        >
          {{ action.label }}
        </a>
      </div>
    </header>
    <section v-if="reliablyData !== null" class="experimentInfo">
      <ExperimentStatus
        :status="statusRandomizer"
        :timestamp="reliablyData.lastExecution.toString()"
      />
      <span class="experimentInfo__creation">
        <span class="experimentInfo__creator">{{
          reliablyData.createdBy
        }}</span>
        created this experiment
        <span><TimeAgo :timestamp="reliablyData.createdAt.toString()" /></span>.
        It was last run
        <TimeAgo :timestamp="reliablyData.lastExecution.toString()" />
      </span>
    </section>
    <section class="experimentMeta">
      <div class="experimentMeta__section">
        <ContributionsRadar :contributions="exp.contributions" />
        <div class="experimentTags">
          <h2>Tags</h2>
          <TagList :tags="exp.tags" />
        </div>
      </div>
      <div class="experimentMeta__section">
        <div class="experimentSsh">
          <h2>Steady State Hypothesis</h2>
          <dl>
            <div>
              <dt class="screen-reader-text">Title</dt>
              <dd class="experimentSsh__title">
                {{ exp["steady-state-hypothesis"].title }}
              </dd>
            </div>
            <div v-if="hasSshProbes">
              <dt class="experimentSsh__label">Probes</dt>
              <dd>
                <SshProbesList
                  :probes="exp['steady-state-hypothesis'].probes!"
                />
              </dd>
            </div>
          </dl>
        </div>
        <div class="experimentExtensions">
          <h2>Extensions</h2>
          <ExperimentGenericList
            v-if="exp.extensions.length"
            :content="exp.extensions"
          />
          <p v-else>This experiment doesn't declare extensions</p>
        </div>
        <div class="experimentControls">
          <h2>Controls</h2>
          <ExperimentGenericList
            v-if="exp.controls.length"
            :content="exp.controls"
          />
          <p v-else>This experiment doesn't declare controls</p>
        </div>
        <div class="experimentMethod">
          <h2>Method</h2>
          <ExperimentMethod v-if="exp.method.length" :method="exp.method" />
          <p v-else>
            This experiment's method doesn't declare any actions or probes
          </p>
        </div>
        <div class="experimentRollbacks">
          <h2>Rollbacks</h2>
          <ExperimentGenericList
            v-if="hasRollbacks"
            :content="exp.rollbacks!"
          />
          <p v-else>This experiment doesn't declare rollbacks</p>
        </div>
      </div>
    </section>
    <section class="experimentExecutions">
      <ExperimentExecutions :experimentId="id!" />
    </section>
    <section id="run">
      <h2>Run this experiment</h2>
      <p>
        We'll put some nice content
        here................................................
      </p>
    </section>
  </article>
  <NoData v-else message="We couldn't find an experiment with this ID." />
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { shortenUuid } from "@/utils/strings";
import type {
  Experiment,
  ExperimentReliablyExtension,
} from "@/types/experiments";
import type { PageHeaderAction } from "@/types/ui-types";

import { experiment, fetchExperiment } from "@/stores/experiments";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import ExperimentStatus from "@/components/experiments/ExperimentStatus.vue";
import ContributionsRadar from "@/components/charts/ContributionsRadar.vue";
import TagList from "@/components/_ui/TagList.vue";
import SshProbesList from "@/components/experiments/SshProbesList.vue";
import ExperimentGenericList from "@/components/experiments/ExperimentGenericList.vue";
import ExperimentMethod from "@/components/experiments/ExperimentMethod.vue";
import ExperimentExecutions from "@/components/executions/ExperimentExecutions.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const exp = ref<Experiment | undefined>(undefined);
const actions: PageHeaderAction[] = [
  {
    to: "#run",
    label: "Run Experiment",
  },
];

const getCurrentId = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("id")) {
    id.value = params.get("id")!;
  }
};

const getExperiment = async () => {
  await fetchExperiment(id.value!);
  exp.value = experiment.get() as Experiment;
};

const setMetaData = () => {
  let title = "Experiment · Reliably";
  let description = "View your Chaos Toolkit experiment details";
  if (exp.value !== undefined) {
    title = `${exp.value.title} · Reliably`;
    description = exp.value.description;
  }
  document.title = title;
  const meta: HTMLElement | null = document.querySelector(
    "meta[name='description']"
  );
  if (meta instanceof HTMLMetaElement) {
    meta.content = description;
  }
};

const reliablyData = computed<ExperimentReliablyExtension | null>(() => {
  if (exp.value === undefined) {
    return null;
  }
  const data = exp.value.extensions.find((ext) => {
    return ext.name === "reliably";
  });
  return data as unknown as ExperimentReliablyExtension;
});

// This is used to make the data look more realistic,
// but will go when we use real data.
const statusRandomizer = computed<string>(() => {
  const statuses = reliablyData.value!.lastStatuses;
  return statuses[Math.floor(Math.random() * statuses.length)];
});

const hasSshProbes = computed<boolean>(() => {
  if (
    exp.value === undefined ||
    exp.value["steady-state-hypothesis"].probes === undefined
  ) {
    return false;
  }
  return exp.value["steady-state-hypothesis"].probes.length > 0;
});

const hasRollbacks = computed<boolean>(() => {
  if (exp.value === undefined || exp.value.rollbacks === undefined) {
    return false;
  }
  return exp.value.rollbacks.length > 0;
});

onMounted(async () => {
  isLoading.value = true;
  getCurrentId();
  await getExperiment();
  setMetaData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.experimentView {
  .experimentInfo {
    &__creation {
      margin-left: var(--space-small);

      color: var(--text-color-dim);
    }

    &__creator {
      font-weight: 500;
    }
  }

  > section + section {
    margin-top: var(--space-large);
  }

  .experimentMeta {
    display: grid;
    grid-template-columns: 1fr 2fr;
    gap: var(--space-medium);

    padding: var(--space-small);

    background-color: var(--section-background);
    border-radius: var(--border-radius-s);

    .experimentSsh {
      h2 {
        margin-top: 0;
      }

      &__title {
        font-size: 1.8rem;
        font-weight: 500;
      }

      &__label {
        color: var(--text-color-dim);
        font-size: 1.4rem;
        text-transform: uppercase;
      }
    }
  }
}
</style>
