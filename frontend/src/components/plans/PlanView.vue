<template>
  <LoadingPlaceholder v-if="isLoading" />
  <article class="planView" v-else-if="p !== undefined && p.id">
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          {{ p.id }}
        </h1>
      </div>
      <div class="pageHeader__actions">
        <button
          class="button button--destructiveLight"
          @click.prevent="displayDelete"
        >
          Delete plan
        </button>
        <a
          :href="`/plans/new/?exp=${planExpsIds}${sanitizeSchedule(
            p.definition.schedule
          )}&d=${p.definition.deployment.deployment_id}&int=${planIntsIds}`"
          class="button button--primary"
        >
          Duplicate plan
        </a>
        <a href="/plans/new/" class="button button--creative">New plan</a>
      </div>
    </header>
    <section class="planInfo">
      <PlanStatus :status="computedStatus" />
      Created <TimeAgo :timestamp="p.created_date!" />
    </section>
    <section class="planDetails">
      <h2>Details</h2>
      <dl class="planDetails__list">
        <div class="planDetails__item">
          <dt>Schedule</dt>
          <dd>{{ p.definition.schedule.type }}</dd>
        </div>
        <div class="planDetails__item">
          <dt>Via agent</dt>
          <dd>{{ p.definition.schedule.via_agent ? "Yes" : "No" }}</dd>
        </div>
        <div class="planDetails__item planDetails__item--env">
          <dt>Environment</dt>
          <dd
            v-if="
              p.definition.environment &&
              p.definition.environment.provider === 'github'
            "
          >
            <GithubLogo title="GitHub Environment" />
            <a :href="`/environments/view/?id=${p.definition.environment}`">{{
              p.definition.environment.name
            }}</a>
          </dd>
          <dd
            v-else-if="
              p.definition.environment &&
              p.definition.environment.provider === 'reliably_cloud'
            "
          >
            <ReliablyLogo title="Reliably Environment" />
            {{ p.definition.environment.id }}
          </dd>
        </div>
        <div class="planDetails__item">
          <dt>Deployment</dt>
          <dd>
            <a
              :href="`/deployments/view/?id=${p.definition.deployment.deployment_id}`"
            >
              {{ deploymentName }}
            </a>
          </dd>
        </div>
      </dl>
    </section>
    <section v-if="hasIntegrations" class="planIntegrations">
      <h2>Integrations</h2>
      <ul class="environmentsList tableList">
        <li class="tableList__row tableList__row--header">
          <div class="tableList__cell"></div>
          <div class="tableList__cell">Name</div>
          <div class="tableList__cell">Provider</div>
        </li>
        <IntegrationPreview
          v-for="i in planIntegrations"
          :integration="i"
          :index="i.id"
          :hideActions="true"
        />
      </ul>
    </section>
    <section class="planExperiments">
      <h2>Experiments</h2>
      <ul class="tableList">
        <li
          v-for="(e, index) in planExperiments"
          :key="index"
          class="tableList__row"
        >
          <div class="tableList__cell">
            <a :href="`/experiments/view/?id=${e.id}`">{{
              e.title ? e.title : shortenUuid(e.id)
            }}</a>
          </div>
        </li>
      </ul>
    </section>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Delete Experiment</template>
      <template #content>
        <ConfirmDeletePlan :id="p.id!" @close="closeDelete" />
      </template>
    </ModalWindow>
  </article>
  <NoData v-else message="We couldn't find a plan with this ID." />
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { shortenUuid, urlToRepository } from "@/utils/strings";
import type {
  Deployment,
  GitHubDeploymentDefinition,
} from "@/types/deployments";
import type { Plan } from "@/types/plans";
import type { Integration } from "@/types/integrations";
import type { PageHeaderAction, Repository } from "@/types/ui-types";

import { plan, fetchPlan, plans } from "@/stores/plans";
import { experiment, fetchExperiment } from "@/stores/experiments";
import { integration, fetchIntegration } from "@/stores/integrations";
import { deployment, fetchDeployment } from "@/stores/deployments";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDeletePlan from "@/components/plans/ConfirmDeletePlan.vue";
import PlanStatus from "@/components/plans/PlanStatus.vue";
import IntegrationPreview from "@/components/integrations/IntegrationPreview.vue";

import GithubLogo from "@/components/svg/GithubLogo.vue";
import ReliablyLogo from "@/components/svg/ReliablyRLogo.vue";
import { hasProp } from "@/utils/objects";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const p = ref<Plan | undefined>(undefined);

const getCurrentId = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("id")) {
    id.value = params.get("id")!;
  }
};

const getPlan = async () => {
  await fetchPlan(id.value!);
  p.value = plan.get() as Plan;
};

const setTitleTag = () => {
  let title = "Plan · Reliably";
  if (p.value !== undefined) {
    title = `Plan ${p.value.id} · Reliably`;
  }
  document.title = title;
};

const computedStatus = computed<{ status: string; error: null | string }>(
  () => {
    return {
      status: p.value!.status,
      error: p.value!.error ? p.value!.error : null,
    };
  }
);

const sanitizeSchedule = (s: Plan["definition"]["schedule"]): string => {
  if (s.type !== "now" && s.type !== "cron") {
    return "";
  } else {
    let schedule: string =
      s.type === "now" ? "now" : s.pattern!.replaceAll(" ", "_");
    if (s.via_agent) {
      return `&s=${schedule}&a=true`;
    } else {
      return `&s=${schedule}&va=false`;
    }
  }
};

const deploymentName = ref<string | null>(null);
const getDeployment = async () => {
  await fetchDeployment(p.value?.definition.deployment.deployment_id!);
  let deploy = deployment.get() as Deployment;
  deploymentName.value = deploy.name;
};

const planExperiments = ref<{ title: string; id: string }[]>([]);
const planExpsIds = ref<string>("");
const buildExperimentsList = async () => {
  p.value?.definition.experiments.forEach(async (e) => {
    await fetchExperiment(e);
    let exp = experiment.get();
    planExperiments.value.push({
      title: exp?.definition.title!,
      id: exp?.id!,
    });
    if (planExpsIds.value === "") {
      planExpsIds.value = exp?.id!;
    } else {
      planExpsIds.value = planExpsIds.value.concat(",", exp?.id!);
    }
  });
};

const hasIntegrations = computed<boolean>(() => {
  const i = p.value?.definition.integrations;
  return i !== undefined && i.length > 0;
});
const planIntegrations = ref<Integration[]>([]);
const planIntsIds = ref<string>("");
async function buildIntegrationsList() {
  if (hasIntegrations) {
    p.value?.definition.integrations!.forEach(async (i) => {
      await fetchIntegration(i);
      let int = integration.get();
      if (int !== null) {
        planIntegrations.value.push(int);
        if (planIntsIds.value === "") {
          planIntsIds.value = int.id!;
        } else {
          planIntsIds.value = planIntsIds.value.concat(",", int.id!);
        }
      }
    });
  }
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
  await getPlan();
  setTitleTag();
  await getDeployment();
  await buildIntegrationsList();
  await buildExperimentsList();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.planView {
  .planInfo {
    margin-bottom: var(--space-medium);
  }

  .planDetails {
    &__list {
      display: flex;
      // flex-direction: column;
      gap: var(--space-medium);
      padding: var(--space-small);

      background-color: var(--section-background);
      border-radius: var(--border-radius-s);

      > div + div {
        padding-left: var(--space-small);

        border-left: 1px solid var(--section-separator-color);
      }
    }

    &__item {
      flex: 1;

      dt {
        color: var(--text-color-dim);
        font-size: 1.4rem;
        text-transform: uppercase;
      }

      &--env {
        dd {
          svg {
            height: 2rem;
            margin-right: 0.4rem;
            vertical-align: -0.3rem;
          }
        }
      }
    }
  }
}
</style>
