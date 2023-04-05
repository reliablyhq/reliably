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
        </h1>
        <!-- <p v-if="exp.definition.description" class="pageHeader__description">
          {{ exp.definition.description }}
        </p> -->
      </div>
      <!-- <div class="pageHeader__actions">
        <button
          class="button button--destructiveLight"
          @click.prevent="displayDelete"
        >
          Delete experiment
        </button>
        <a :href="`/plans/new/?exp=${exp.id}`" class="button button--creative">
          Run experiment
        </a>
      </div> -->
    </header>
    <section class="integrationSection">
      <h2>Integration</h2>
      <dl>
        <div>
          <dt>Created</dt>
          <dd><TimeAgo :timestamp="int.created_date" /></dd>
        </div>
        <div>
          <dt>Vendor</dt>
          <dd>{{ int.vendor }}</dd>
        </div>
        <div>
          <dt>Provider</dt>
          <dd>{{ int.provider }}</dd>
        </div>
        <div>
          <dt>ID</dt>
          <dd>
            <span :title="int.id">{{ shortenUuid(int.id) }}</span>
          </dd>
        </div>
      </dl>
    </section>
    <div>{{ integrationInfo }}</div>
    <!-- <section class="experimentMeta">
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
    </section> -->
    <!-- <ModalWindow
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
    </ModalWindow> -->
  </article>
  <NoData v-else message="We couldn't find an experiment with this ID." />
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted } from "vue";
import type { Integration } from "@/types/integrations";
import type { Environment } from "@/types/environments";
import { useStore } from "@nanostores/vue";

import { integration, fetchIntegration } from "@/stores/integrations";
import { environment, fetchEnvironment } from "@/stores/environments";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";

import { shortenUuid } from "@/utils/strings";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const int = useStore(integration);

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

const integrationInfo = useStore(environment);
async function getIntegrationInfo() {
  await fetchEnvironment(int.value?.environment_id!);
}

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
  await getIntegrationInfo();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.integrationView {
  > section + section {
    margin-top: var(--space-medium);
  }

  .integrationSection {
    > div,
    > dl {
      margin: 0;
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
  }
}
</style>
