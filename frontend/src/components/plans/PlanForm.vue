<template>
  <form class="planForm form">
    <fieldset>
      <div class="inputWrapper">
        <label for="type">Deployment</label>
        <select
          name="deployment"
          id="deployment"
          v-model="planDeploymentId"
          required
        >
          <option value="">Select a deployment</option>
          <option v-for="d in deploys" :value="d.id">
            {{ d.name }}
          </option>
        </select>
      </div>
    </fieldset>
    <fieldset>
      <legend>Select at least one experiment</legend>
      <div class="planForm__experiments">
        <div>
          <div
            v-for="(e, index) in exps"
            :index="index"
            class="inputWrapper inputWrapper--tick"
          >
            <input
              type="checkbox"
              :value="e.id"
              :id="`exp-${index}`"
              :name="`exp-${index}`"
              v-model="planExperiments"
            />
            <label :for="`exp-${index}`">{{ e.title }}</label>
          </div>
        </div>
      </div>
    </fieldset>
    <fieldset class="noLegend">
      <div class="inputWrapper">
        <label for="schedule">Schedule</label>
        <input
          type="text"
          name="schedule"
          id="schedule"
          v-model="planSchedule"
          required
        />
        <p class="inputWrapper__info">
          Enter a
          <a
            href="https://man7.org/linux/man-pages/man5/crontab.5.html"
            target="_blank"
            rel="noopener noreferer"
            >CRON</a
          >
          schedule. Use <code>now</code> to run your experiments as soon as
          possible.
        </p>
      </div>
      <div class="inputWrapper">
        <button
          @click.prevent="proceed"
          :disabled="isSubmitDisabled"
          class="button button--primary"
        >
          Submit
        </button>
      </div>
    </fieldset>
  </form>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { useStore } from "@nanostores/vue";
import type { Plan } from "@/types/plans";
import type { Deployment } from "@/types/deployments";
import type { Experiment } from "@/types/experiments";
import {
  deployments,
  fetchDeployments,
  deployment,
  fetchDeployment,
} from "@/stores/deployments";
import { experiments, fetchExperiments } from "@/stores/experiments";
import { createPlan } from "@/stores/plans";

const planDeploymentId = ref<string>("");
const planExperiments = ref<string[]>([]);
const planSchedule = ref<string>("");

const isSubmitDisabled = computed<boolean>(() => {
  return (
    planDeploymentId.value === "" ||
    planExperiments.value.length === 0 ||
    planSchedule.value === ""
  );
});

const deploys = ref<{ name: string; id: string }[]>([]);
const totalDeploys = ref<number>(0);
const deploysPage = ref<number>(1);
const getDeployments = async () => {
  await fetchDeployments(deploysPage.value);
  let latestDeploys = useStore(deployments);
  latestDeploys.value.deployments.forEach((d: Deployment) => {
    deploys.value.push({
      name: d.name,
      id: d.id!,
    });
  });
  deploysPage.value++;
};
const getMoreDeployments = async () => {
  for (let i: number = 1; 10 * i < totalDeploys.value; i++) {
    await getDeployments();
  }
};

const exps = ref<{ title: string; id: string }[]>([]);
const totalExps = ref<number>(0);
const expsPage = ref<number>(1);
const getExperiments = async () => {
  await fetchExperiments(expsPage.value);
  let latestExps = useStore(experiments);
  latestExps.value.experiments.forEach((e) => {
    exps.value.push({
      title: e.title,
      id: e.id!,
    });
  });
  totalExps.value = latestExps.value.total;
  expsPage.value++;
};
const getMoreExperiments = async () => {
  for (let i: number = 1; 10 * i < totalExps.value; i++) {
    await getExperiments();
  }
};

const proceed = async () => {
  await fetchDeployment(planDeploymentId.value);
  const targetDeployment = useStore(deployment);
  let newPlan: Plan = {
    definition: {
      environment: {
        type: targetDeployment.value?.definition.type!,
        name: targetDeployment.value?.definition.name!,
      },
      deployment: {
        deployment_id: targetDeployment.value?.id!,
      },
      schedule: {
        type: planSchedule.value,
      },
      experiments: planExperiments.value,
    },
  };
  createPlan(newPlan);
};

onMounted(async () => {
  await getDeployments();
  await getMoreDeployments();
  await getExperiments();
  await getMoreExperiments();
});
</script>

<style lang="scss" scoped>
.planForm {
  position: relative;

  display: flex;
  flex-direction: column;
  gap: var(--space-medium);
  margin-right: auto;
  margin-left: auto;
  padding: var(--space-medium);
  width: 50rem;
  max-width: 100%;

  background-color: var(--section-background);
  border-radius: var(--border-radius-m);

  color: var(--text-color-bright);

  &__experiments {
    position: relative;

    // margin-bottom: var(--space-medium);

    > div {
      margin-top: calc(-1 * var(--space-small));
      max-height: 30rem;
      overflow-y: auto;
      padding: var(--space-medium) 0;
    }

    &::after,
    &::before {
      content: "";

      position: absolute;
      left: 0;
      z-index: 2;

      display: block;
      height: var(--space-small);
      width: 100%;
    }

    &::before {
      top: 0;

      background: linear-gradient(
        to top,
        transparent,
        var(--section-background)
      );
    }

    &::after {
      bottom: 0;

      background: linear-gradient(
        to bottom,
        transparent,
        var(--section-background)
      );
    }
  }
}
</style>
