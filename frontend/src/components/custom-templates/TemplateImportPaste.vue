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
            v-model="jsonInput"
            @keyup="checkInputIsValid"
          ></textarea>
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
import { isStringSerializedJson } from "@/utils/strings";
import { checkExperiment } from "@/utils/experiments";

const props = defineProps<{
  modelValue: string;
}>();
const { modelValue } = toRefs(props);

const emit = defineEmits(["update:modelValue"]);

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
    if (jsonInput.value !== "") {
      if (isStringSerializedJson(jsonInput.value)) {
        const experimentJson = JSON.parse(jsonInput.value);
        let check = checkExperiment(experimentJson);
        if (check === "") {
          isFileValidExperiment.value = true;
          message.value = "";
        } else {
          isFileValidExperiment.value = false;
          message.value = `Input is not a valid Chaos Toolkit experiment: ${check}.`;
        }
      } else {
        isFileValidExperiment.value = false;
        message.value = "Input is not valid JSON";
      }
    }
  }, 500);
};

// Emit to parent when there's a change
watch(isFileValidExperiment, async () => {
  console.log("A");
  if (isFileValidExperiment.value) {
    console.log("B");
    emit("update:modelValue", jsonInput.value);
  }
});
</script>

<style lang="scss" scoped>
.templateImportPaste {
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
}
</style>
