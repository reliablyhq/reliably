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
          <p class="inputWrapper__help experimentImportPaste__info">
            {{ message }}
          </p>
        </div>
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
import { ref, computed, onMounted } from "vue";
import { importExperiment } from "@/stores/experiments";
import { isStringSerializedJson } from "@/utils/strings";
import { isExperiment } from "@/utils/experiments";

const jsonInput = ref<string>("");
const isFileValidExperiment = ref<boolean>(false);
const errorState = computed<boolean>(() => {
  return jsonInput.value !== "" && !isFileValidExperiment.value;
});
const message = ref<string>("");

let timeout: ReturnType<typeof setTimeout> | null = null;
const checkInputIsValid = () => {
  // clear timeout variable
  if (timeout !== null) {
    clearTimeout(timeout);
  }

  timeout = setTimeout(function () {
    console.log("key up");
    if (jsonInput.value !== "") {
      if (isStringSerializedJson(jsonInput.value)) {
        const experimentJson = JSON.parse(jsonInput.value);
        if (isExperiment(experimentJson)) {
          isFileValidExperiment.value = true;
          message.value = "";
        } else {
          isFileValidExperiment.value = false;
          message.value = "Input is not a valid Chaos Toolkit experiment";
        }
      } else {
        isFileValidExperiment.value = false;
        message.value = "Input is not valid JSON";
      }
    } else {
      message.value = "";
    }
  }, 500);
};

const isImportDisabled = computed<boolean>(() => {
  return jsonInput.value === "" || !isFileValidExperiment.value;
});

const importFromJson = async () => {
  let e: string = `{experiment: ${jsonInput.value}}`;
  await importExperiment(e);
};

onMounted(() => {
  console.log("mounted");
});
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
