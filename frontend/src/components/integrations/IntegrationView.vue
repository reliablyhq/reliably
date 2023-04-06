<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <article
    class="integrationView"
    v-else-if="int !== undefined && int !== null && int.id !== undefined"
  >
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          <IntegrationVendorIcon
            v-if="int.vendor && int.vendor !== null"
            :vendor="int.vendor"
          />
          {{ int.name }}
        </h1>
        <div class="pageHeader__description">{{ int.id }}</div>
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
      <h2>Details</h2>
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
      </dl>
    </section>
    <section v-if="integrationSettings !== null" class="integrationSection">
      <h2>Settings</h2>
      <GcpOTSettings
        v-if="displayGcpOpenTelemetry"
        :settings="(integrationSettings as Environment)"
      />
      <DynatraceOTSettings
        v-if="displayDynatraceOpenTelemetry"
        :settings="(integrationSettings as Environment)"
      />
      <HoneycombOTSettings
        v-if="displayHoneycombOpenTelemetry"
        :settings="(integrationSettings as Environment)"
      />
      <SlackSettings
        v-if="displaySlack"
        :settings="(integrationSettings as Environment)"
      />
      <OpenAiSettings
        v-if="displayOpenAi"
        :settings="(integrationSettings as Environment)"
      />
      <AutoPauseSettings
        v-if="displayAutoPause"
        :settings="(integrationSettings as Environment)"
      />
      <PrechecksSettings
        v-if="displayPrechecks"
        :settings="(integrationSettings as Environment)"
      />
      <SafeguardsSettings
        v-if="displaySafeguards"
        :settings="(integrationSettings as Environment)"
      />
    </section>
    <div>{{ integrationSettings }}</div>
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

import GcpOTSettings from "@/components/integrations/settings/GcpOTSettings.vue";
import DynatraceOTSettings from "@/components/integrations/settings/DynatraceOTSettings.vue";
import HoneycombOTSettings from "@/components/integrations/settings/HoneycombOTSettings.vue";
import SlackSettings from "@/components/integrations/settings/SlackSettings.vue";
import OpenAiSettings from "@/components/integrations/settings/OpenAiSettings.vue";
import AutoPauseSettings from "@/components/integrations/settings/AutoPauseSettings.vue";
import PrechecksSettings from "@/components/integrations/settings/PrechecksSettings.vue";
import SafeguardsSettings from "@/components/integrations/settings/SafeguardsSettings.vue";
import IntegrationVendorIcon from "@/components/integrations/IntegrationVendorIcon.vue";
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

const displayGcpOpenTelemetry = computed<boolean>(() => {
  return int.value?.provider === "opentelemetry" && int.value.vendor === "gcp";
});
const displayDynatraceOpenTelemetry = computed<boolean>(() => {
  return int.value?.provider === "opentelemetry" &&
    int.value.vendor === "dynatrace";
});
const displayHoneycombOpenTelemetry = computed<boolean>(() => {
  return int.value?.provider === "opentelemetry" &&
    int.value.vendor === "honeycomb";
});
const displayOpenAi = computed<boolean>(() => {
  return int.value?.provider === "chatgpt" && int.value.vendor === "openai";
});
const displaySlack = computed<boolean>(() => {
  return int.value?.provider === "slack" && int.value.vendor === "slack";
});
const displayAutoPause = computed<boolean>(() => {
  return int.value?.provider === "autopause" && int.value.vendor === "reliably";
});
const displayPrechecks = computed<boolean>(() => {
  return int.value?.provider === "prechecks" && int.value.vendor === "reliably";
});
const displaySafeguards = computed<boolean>(() => {
  return int.value?.provider === "safeguards" &&
    int.value.vendor === "reliably";
});

const integrationSettings = useStore(environment);
async function getIntegrationSettings() {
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
  await getIntegrationSettings();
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
