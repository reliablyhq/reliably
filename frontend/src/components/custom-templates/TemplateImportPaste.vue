<template>
  <div class="templateImportPaste">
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
            v-model="rawInput"
            @keyup="checkInputIsValid"
          ></textarea>
          <div v-if="inputType !== ''" class="templateImportPaste__type">
            {{ inputType }}
          </div>
          <p
            class="inputWrapper__help experimentImportPaste__info"
            v-html="message"
          ></p>
        </div>
      </fieldset>
    </form>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, watch } from "vue";
import * as yaml from "js-yaml";
import { isStringSerializedJson } from "@/utils/strings";
import { checkExperiment } from "@/utils/experiments";

const props = defineProps<{
  modelValue: string;
}>();
const { modelValue } = toRefs(props);

const emit = defineEmits(["update:modelValue"]);

const rawInput = ref<string>("");
const inputType = ref<string>("");
const experimentJson = ref<any>(null);
const isFileReadable = ref<boolean>(false);
const isFileValidExperiment = ref<boolean>(false);
const errorState = computed<boolean>(() => {
  return (
    rawInput.value !== "" &&
    (!isFileReadable.value || !isFileValidExperiment.value)
  );
});
const message = ref<string>("");

let timeout: ReturnType<typeof setTimeout> | null = null;
const checkInputIsValid = () => {
  // clear timeout variable
  if (timeout !== null) {
    clearTimeout(timeout);
  }

  timeout = setTimeout(function () {
    console.log("checking input");
    if (rawInput.value !== "") {
      if (isStringSerializedJson(rawInput.value)) {
        experimentJson.value = JSON.parse(rawInput.value);
        isFileReadable.value = true;
        inputType.value = "JSON";
      } else {
        try {
          experimentJson.value = yaml.load(rawInput.value);
          isFileReadable.value = true;
          inputType.value = "YAML";
        } catch (e) {
          isFileReadable.value = false;
          message.value = "Input is not valid JSON nor YAML";
        }
      }

      if (isFileReadable.value) {
        let check = checkExperiment(experimentJson.value);
        if (check === "") {
          isFileValidExperiment.value = true;
          message.value = "";
        } else {
          isFileValidExperiment.value = false;
          message.value = `Input is not a valid Chaos Toolkit experiment: ${check}.`;
        }
      }
    } else {
      isFileValidExperiment.value = false;
      message.value = "Input is not valid";
    }
  }, 500);
};

// Emit to parent when there's a change
watch(isFileValidExperiment, async () => {
  if (isFileValidExperiment.value) {
    emit("update:modelValue", JSON.stringify(experimentJson.value));
  } else {
    emit("update:modelValue", "");
  }
});
</script>

<style lang="scss" scoped>
.templateImportPaste {
  position: relative;

  .inputWrapper {
    max-width: unset;

    textarea {
      height: 20rem;
      // resize: none;
      margin-top: 0;
    }
  }

  &__info {
    min-height: 2.1rem;
  }

  &__type {
    position: absolute;
    top: 1.2rem;
    right: 1.2rem;

    padding: 0.3rem 0.6rem;

    background-color: var(--green-500);
    border-radius: var(--border-radius-s);

    color: white;
    font-size: 1.4rem;
    font-weight: 600;
  }
}
</style>
