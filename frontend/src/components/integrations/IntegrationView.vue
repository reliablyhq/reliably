<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <article
    class="integrationView"
    v-else-if="int !== undefined && int !== null && int.id !== undefined"
  >
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          {{ int.name }}
          <small>{{ shortenUuid(exp.definition.uuid!) }}</small>
        </h1>
        <p v-if="exp.definition.description" class="pageHeader__description">
          {{ exp.definition.description }}
        </p>
      </div>
      <div class="pageHeader__actions">
        <button
          class="button button--destructiveLight"
          @click.prevent="displayDelete"
        >
          Delete experiment
        </button>
        <a :href="`/plans/new/?exp=${exp.id}`" class="button button--creative">
          Run experiment
        </a>
      </div>
    </header>
    <section class="experimentInfo">
      <ExperimentStatus :status="lastStatus" :timestamp="lastExecution" />
      <span class="experimentInfo__creation">
        <span v-if="exp.created_by" class="experimentInfo__creator">
          <span>{{ exp.created_by }}</span> created this experiment
        </span>
        <span v-else>Experiment created </span>
        <span><TimeAgo :timestamp="exp.created_date.toString()" /></span>.
        <span v-if="lastExecution">
          It was last run <TimeAgo :timestamp="lastExecution" />
        </span>
      </span>
    </section>
    <section class="experimentMeta">
      <button
        @click="displayExperimentDefinition"
        class="button button--icon experimentMeta__src hasTooltip hasTooltip--center-left"
        aria-label="View Experiment"
        label="View Experiment"
      >
        {&nbsp;}
      </button>
      <div class="experimentMeta__section">
        <ContributionsRadar :contributions="exp.definition.contributions" />
        <div class="experimentTags">
          <h2>Tags</h2>
          <TagList v-if="hasTags" :tags="exp.definition.tags!" />
          <p v-else>This experiment doesn't declare tags.</p>
        </div>
      </div>
      <div class="experimentMeta__section">
        <div class="experimentSsh">
          <h2>Steady State Hypothesis</h2>
          <dl v-if="hasSSh">
            <div>
              <dt class="screen-reader-text">Title</dt>
              <dd class="experimentSsh__title">
                {{ exp.definition["steady-state-hypothesis"]!.title }}
              </dd>
            </div>
            <div v-if="hasSshProbes">
              <dt class="experimentSsh__label">Probes</dt>
              <dd>
                <SshProbesList
                  :probes="exp.definition['steady-state-hypothesis']!.probes!"
                />
              </dd>
            </div>
          </dl>
          <p v-else>
            This experiment doesn't declare a steady-state hypothesis
          </p>
        </div>
        <div class="experimentControls">
          <h2>Controls</h2>
          <ExperimentGenericList
            v-if="hasControls"
            :content="exp.definition.controls!"
          />
          <p v-else>This experiment doesn't declare controls</p>
        </div>
        <div class="experimentMethod">
          <h2>Method</h2>
          <ExperimentMethod v-if="hasMethod" :method="exp.definition.method!" />
          <p v-else>
            This experiment's method doesn't declare any actions or probes
          </p>
        </div>
        <div class="experimentRollbacks">
          <h2>Rollbacks</h2>
          <ExperimentGenericList
            v-if="hasRollbacks"
            :content="exp.definition.rollbacks!"
          />
          <p v-else>This experiment doesn't declare rollbacks</p>
        </div>
      </div>
    </section>
    <section class="experimentExecutionsChart">
      <ExecutionsPerExperimentStack :experimentId="exp.id" />
    </section>
    <section class="experimentPlans">
      <ExperimentPlans :experimentId="exp.id" />
    </section>
    <section ref="experimentExecutions" class="experimentExecutions">
      <ExperimentExecutions :experimentId="exp.id" />
    </section>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Delete Experiment</template>
      <template #content>
        <ConfirmDeleteExperiment :id="exp.id" @close="closeDelete" />
      </template>
    </ModalWindow>
    <ModalWindow
      v-if="isDefinitionDisplayed"
      :isUnlimited="true"
      :hasCloseButton="true"
      @close="closeExperimentDefinition"
    >
      <template #title>Experiment Definition</template>
      <template #content>
        <JsonViewer :json="JSON.stringify(exp.definition, null, 2)" />
      </template>
    </ModalWindow>
  </article>
  <NoData v-else message="We couldn't find an experiment with this ID." />
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from "vue";
import type { Integration } from "@/types/integrations";
import { useStore } from "@nanostores/vue";

import { integration, fetchIntegration } from "@/stores/integrations";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const int: Integration = useStore(integration)

const getCurrentId = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("id")) {
    id.value = params.get("id")!;
  }
};

const getIntegration = async () => {
  await fetchIntegration(id.value!);
};

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentId();
  await getIntegration();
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
      span {
        font-weight: 500;
      }
    }
  }

  > section + section {
    margin-top: var(--space-large);
  }

  .experimentMeta {
    position: relative;

    display: grid;
    grid-template-columns: 1fr 2fr;
    gap: var(--space-medium);

    padding: var(--space-small);

    background-color: var(--section-background);
    border-radius: var(--border-radius-s);

    &__section {
      > div + div {
        margin-top: var(--space-medium);
      }
    }

    &__src {
      position: absolute;
      top: var(--space-small);
      right: var(--space-small);

      display: flex;
      align-items: center;
      justify-content: center;

      font-size: 1.8rem;
      font-weight: 500;
    }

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
