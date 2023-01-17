<template>
  <form class="scaleDeploymentDownVerificationForm starterForm form">
    <fieldset>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isNameValid }"
      >
        <label for="label_selector">Deployment Name (required)</label>
        <input
          type="text"
          name="name"
          id="name"
          v-model="name"
          @blur="onNameBlur"
          required
        />
        <p
          v-if="!isNameValid"
          class="inputWrapper__help inputWrapper__help--error"
        >
          Deployment name must be set.
        </p>
      </div>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isScaleDownValid }"
      >
        <label for="scaleDownNumber">Number of replicas to scale down to (required)</label>
        <input
          type="number"
          name="scaleDownNumber"
          id="scaleDownNumber"
          min="0"
          v-model="scaleDownNumber"
          @blur="onScaleDownValidBlur"
          required
        />
        <p
          v-if="!onScaleDownValidBlur"
          class="inputWrapper__help inputWrapper__help--error"
        >
          You cannot scale down a deployment to less than 0 replicas
        </p>
      </div>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isScaleUpValid }"
      >
        <label for="scaleUpNumber">Number of replicas to scale back up to (required)</label>
        <input
          type="number"
          name="scaleUpNumber"
          id="scaleUpNumber"
          min="1"
          v-model="scaleUpNumber"
          @blur="onScaleUpValidBlur"
          required
        />
        <p
          v-if="!onScaleUpValidBlur"
          class="inputWrapper__help inputWrapper__help--error"
        >
          You cannot scale up a deployment to less than 1 replica
        </p>
      </div>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isWaitForValid }"
      >
        <label for="scaleUpNumber">Wait in seconds before scaling back up (required)</label>
        <input
          type="number"
          name="waitFor"
          id="waitFor"
          min="0"
          v-model="waitFor"
          @blur="onWaitFordBlur"
          placeholder="30"
          required
        />
        <p
          v-if="!onWaitFordBlur"
          class="inputWrapper__help inputWrapper__help--error"
        >
          Waiting, before scaling nack up, must be a positive number or zero.
        </p>
      </div>
      <ExperimentContributions v-model="contributions" />
      <ExperimentTags v-model="tags" />
      <div class="inputWrapper">
        <button
          @click.prevent="create(false)"
          :disabled="isSubmitDisabled"
          class="button button--primary"
        >
          Create
        </button>
        <button
          @click.prevent="create(true)"
          :disabled="isSubmitDisabled"
          class="button button--creative"
        >
          Create and run
        </button>
      </div>
    </fieldset>
  </form>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";
import type {
  ExperimentDefinition,
  ExperimentImportPayload,
  Contributions,
  Action,
} from "@/types/experiments";
import { importExperiment } from "@/stores/experiments";
import ExperimentContributions from "@/components/experiments/ExperimentContributions.vue";
import ExperimentTags from "@/components/experiments/ExperimentTags.vue";

const name = ref<string>("");
const isNameValid = ref<boolean>(true);
const onNameBlur = (): void => {
  if (name.value === "") {
    isNameValid.value = true;
  } else {
    if (!name.value.includes("=")) {
        isNameValid.value = false;
    }
  }
};

const scaleDownNumber = ref<number>(1);
const isScaleDownValid = ref<boolean>(true);
const onScaleDownValidBlur = (): void => {
  if (scaleDownNumber.value < 0) {
    isScaleDownValid.value = false;
  } else {
    isScaleDownValid.value = true;
  }
};

const scaleUpNumber = ref<number>(1);
const isScaleUpValid = ref<boolean>(true);
const onScaleUpValidBlur = (): void => {
  if (scaleUpNumber.value < 1) {
    isScaleUpValid.value = false;
  } else {
    isScaleUpValid.value = true;
  }
};

const waitFor = ref<number>(30);
const isWaitForValid = ref<boolean>(true);
const onWaitFordBlur = (): void => {
  if (scaleUpNumber.value < 0) {
    isScaleUpValid.value = false;
  } else {
    isScaleUpValid.value = true;
  }
};

const contributions = ref<Contributions>({
  availability: "none",
  latency: "none",
  security: "none",
  performance: "none",
});

const tags = ref<string[]>([]);

let verification: ExperimentDefinition = {
  version: "1.0.0",
  title: "Scaling deployment down has minimum impact over our availability",
  description: "How far down can we scale our deployment and still meet our criteria",
  tags: ["kubernetes", "deployment"],
  contributions: {
    availability: "high",
    security: "none",
    performance: "none",
  },
  method: [
    {
      type: "action",
      name: "scale-deployment-down",
      provider: {
        type: "python",
        module: "chaosk8s.deployment.actions",
        func: "scale_deployment",
        arguments: {
          name: "${reliably_deployment_name}",
          replicas: "${reliably_deployment_down}"
        }
      },
      pauses: {
        after: 30
      }
    }
  ],
  rollbacks: [
    {
      type: "action",
      name: "scale-deployment-up",
      provider: {
        type: "python",
        module: "chaosk8s.deployment.actions",
        func: "scale_deployment",
        arguments: {
          name: "${reliably_deployment_name}",
          replicas: "${reliably_deployment_up}"
        }
      }
    }
  ]
};

const isSubmitDisabled = computed<boolean>(() => {
  return (
    name.value === "" || !isNameValid.value
  );
});

const create = async (run: boolean) => {
  if (!isSubmitDisabled.value) {
    verification.title = `Scale down Kubernetes deployment '${name.value}' to ${scaleDownNumber.value} replicas during ${waitFor.value}s`
    verification.contributions = contributions.value;
    verification.tags = tags.value;
    verification.configuration = {
      reliably_deployment_name: name.value,
      reliably_deployment_down: scaleDownNumber.value,
      reliably_deployment_up: scaleUpNumber.value
    };
    let action = verification.method?.at(0) as Action;
    action.pauses = {
      after: waitFor.value
    };

    let e: ExperimentImportPayload = {
      experiment: JSON.stringify(verification),
    };
    if (run) {
      await importExperiment(e, true);
    } else {
      await importExperiment(e);
    }
  }
};
</script>

<style lang="scss" scoped>
.scaleDeploymentDownVerificationForm {
  &__delay {
    > div {
      display: flex;
      flex-wrap: wrap;
      gap: var(--space-small);

      > input,
      > select {
        width: 12rem;
      }
    }
  }
}
</style>
