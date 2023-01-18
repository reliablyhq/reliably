<template>
    <form class="denyEgressVerificationForm starterForm form">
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
            v-model="labelSelector"
            @blur="onLabelSelectorBlur"
            required
          />
          <p
            v-if="!isLabelSelectorValid"
            class="inputWrapper__help inputWrapper__help--error"
          >
            Label selectors must be set.
          </p>
        </div>
        <div
          class="inputWrapper"
          :class="{ 'inputWrapper--error': !isWaitForValid }"
        >
          <label for="scaleUpNumber">Wait in seconds before allowing egress again (required)</label>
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
            Waiting, before allowing egress again, must be a positive number or zero.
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
  
  const labelSelector = ref<string>("");
  const isLabelSelectorValid = ref<boolean>(true);
  const onLabelSelectorBlur = (): void => {
    if (labelSelector.value === "") {
        isLabelSelectorValid.value = false;
    } else {
      if (!labelSelector.value.includes("=")) {
        isLabelSelectorValid.value = false;
      }
    }
  };

  const waitFor = ref<number>(30);
  const isWaitForValid = ref<boolean>(true);
  const onWaitFordBlur = (): void => {
    if (waitFor.value < 0) {
        isWaitForValid.value = false;
    } else {
        isWaitForValid.value = true;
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
    title: "Losing egress from pods should be alerted in some capacity",
    description: "Egress loss from pods is a pretty bad condition that we need to monitor for",
    tags: ["kubernetes", "pod", "egress"],
    contributions: {
        availability: "high",
        security: "none",
        performance: "none",
    },
    method: [
        {
            type: "action",
            name: "deny-egress-from-pods",
            provider: {
                type: "python",
                module: "chaosk8s.networking.actions",
                func: "deny_all_egress",
                arguments: {
                    label_selectors: "${reliably_pod_label_selectors}"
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
            name: "undo-deny-egress-from-pods",
            provider: {
                type: "python",
                module: "chaosk8s.networking.actions",
                func: "remove_deny_all_egress",
            }
        }
    ]
    };
  
  const isSubmitDisabled = computed<boolean>(() => {
    return (
        !isWaitForValid.value || !isLabelSelectorValid.value
    );
  });
  
  const create = async (run: boolean) => {
    if (!isSubmitDisabled.value) {
      verification.title = `Drop egress from pods '${labelSelector.value}' during ${waitFor.value}s`
      verification.contributions = contributions.value;
      verification.tags = tags.value;
      verification.configuration = {
        reliably_pod_label_selectors: labelSelector.value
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
  .denyEgressVerificationForm {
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
  