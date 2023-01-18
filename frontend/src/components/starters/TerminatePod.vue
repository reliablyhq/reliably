<template>
  <form class="terminatePodVerificationForm starterForm form">
    <fieldset>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isLabelSelectorValid }"
      >
        <label for="label_selector">Label Selector (required)</label>
        <input
          type="text"
          name="label_selector"
          id="label_selector"
          v-model="podLabelSelector"
          @blur="onLabelselectorBlur"
          placeholder="app=my-app,other=value"
          required
        />
        <p class="inputWrapper__help">A list of comma-separated selectors.</p>
        <p
          v-if="!isLabelSelectorValid"
          class="inputWrapper__help inputWrapper__help--error"
        >
          Label doesn't seem to be a valid selector.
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
} from "@/types/experiments";
import { importExperiment } from "@/stores/experiments";
import ExperimentContributions from "@/components/experiments/ExperimentContributions.vue";
import ExperimentTags from "@/components/experiments/ExperimentTags.vue";

const podLabelSelector = ref<string>("");
const isLabelSelectorValid = ref<boolean>(true);
const onLabelselectorBlur = (): void => {
  if (podLabelSelector.value === "") {
    isLabelSelectorValid.value = true;
  } else {
    isLabelSelectorValid.value = true;
    const arr: string[] = podLabelSelector.value.split(",");
    arr.every((l) => {
      if (l !== "") {
        let index = l.indexOf("=");
        if (index === -1 || index === 0 || index === l.length - 1) {
          isLabelSelectorValid.value = false;
        } else {
          return true;
        }
      }
    });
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
  title: "Temporarily losing capacity does not impact our availability",
  description:
    "Evaluate the impact of randomly losing a bit of capacity in the a service. This may inform us if we need to increase or decrease it.",
  tags: ["kubernetes", "pod"],
  contributions: {
    availability: "high",
    security: "none",
    performance: "none",
  },
  method: [
    {
      type: "action",
      name: "terminate-service-pod",
      provider: {
        type: "python",
        module: "chaosk8s.pod.actions",
        func: "terminate_pods",
        arguments: {
          label_selector: "${reliably_pod_label_selector}",
        },
      },
    },
  ],
};

const isSubmitDisabled = computed<boolean>(() => {
  return podLabelSelector.value === "" || !isLabelSelectorValid.value;
});

const create = async (run: boolean) => {
  if (!isSubmitDisabled.value) {
    verification.title = `Restarting pods labelled '${podLabelSelector.value}'`;
    verification.contributions = contributions.value;
    verification.tags = tags.value;
    verification.configuration = {
      reliably_pod_label_selector: podLabelSelector.value,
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
.terminatePodVerificationForm {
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
