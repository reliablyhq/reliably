<template>
  <div class="experimentImportPaste">
    <form class="form">
      <fieldset>
        <div
          class="inputWrapper"
          :class="{ 'inputWrapper--error': errorState }"
        >
          <label class="screen-reader-text" for="jsonInput">
            Paste the content of your experiment JSON file
          </label>
          <textarea
            name="jsonInput"
            id="jsonInput"
            wrap="off"
            v-model="jsonInput"
            @keyup="checkInputIsValid"
          ></textarea>
          <p
            class="inputWrapper__help experimentImportPaste__info"
            v-html="message"
          ></p>
        </div>
        <ExperimentContributions
          v-if="areContributionsDisplayed"
          v-model="contributions"
          :import-mode="true"
        />
        <div class="inputWrapper">
          <button
            @click.prevent="importFromJson"
            class="button button--primary"
            :disabled="isImportDisabled"
          >
            Import
          </button>
        </div>
      </fieldset>
    </form>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";
import { importExperiment } from "@/stores/experiments";
import { isStringSerializedJson } from "@/utils/strings";
import { checkExperiment } from "@/utils/experiments";
import type {
  ExperimentImportPayload,
  ExperimentDefinition,
  Contributions,
} from "@/types/experiments";
import ExperimentContributions from "@/components/experiments/ExperimentContributions.vue";

const jsonInput = ref<string>("");
const isFileValidExperiment = ref<boolean>(false);
const errorState = computed<boolean>(() => {
  return jsonInput.value !== "" && !isFileValidExperiment.value;
});
const message = ref<string>("");
const contributions = ref<Contributions>({
  availability: "none",
  latency: "none",
  security: "none",
  performance: "none",
});
const areContributionsDisplayed = ref<boolean>(false);

let timeout: ReturnType<typeof setTimeout> | null = null;
const checkInputIsValid = () => {
  // clear timeout variable
  if (timeout !== null) {
    clearTimeout(timeout);
  }

  timeout = setTimeout(function () {
    if (jsonInput.value !== "") {
      if (isStringSerializedJson(jsonInput.value)) {
        const experimentJson = JSON.parse(jsonInput.value);
        let check = checkExperiment(experimentJson);
        if (check === "") {
          isFileValidExperiment.value = true;
          message.value = "";
          if (
            (experimentJson as ExperimentDefinition).contributions ===
              undefined ||
            Object.entries(
              (experimentJson as ExperimentDefinition).contributions!
            ).length === 0
          ) {
            areContributionsDisplayed.value = true;
          }
        } else {
          isFileValidExperiment.value = false;
          message.value = `Input is not a valid Chaos Toolkit experiment: ${check}.`;
        }
      } else {
        isFileValidExperiment.value = false;
        message.value = "Input is not valid JSON";
      }
    } else {
      areContributionsDisplayed.value = false;
      message.value = "";
    }
  }, 500);
};

const isImportDisabled = computed<boolean>(() => {
  return jsonInput.value === "" || !isFileValidExperiment.value;
});

const importFromJson = async () => {
  let input: string = jsonInput.value;
  if (areContributionsDisplayed) {
    let experimentJson = JSON.parse(jsonInput.value);
    (experimentJson as ExperimentDefinition).contributions =
      contributions.value;
    input = JSON.stringify(experimentJson);
  }
  let e: ExperimentImportPayload = {
    experiment: input,
  };
  await importExperiment(e);
};
</script>

<style lang="scss" scoped>
.experimentImportPaste {
  .inputWrapper {
    max-width: unset;

    textarea {
      height: 40rem;
      resize: none;
    }
  }

  &__info {
    min-height: 2.1rem;
  }
}
</style>
