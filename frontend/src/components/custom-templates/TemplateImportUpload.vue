<template>
  <div class="experimentImportUpload">
    <DropZone @files-dropped="handleExperimentFile" :status="dropZoneStatus">
      <p>Drag and drop an experiment JSON file</p>
    </DropZone>
    <p
      class="experimentImportUpload__info"
      :class="messageClassObject"
      v-html="message"
    ></p>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, watch } from "vue";
import * as yaml from "js-yaml";

import DropZone from "@/components/_ui/DropZone.vue";

import { isStringSerializedJson } from "@/utils/strings";
import { checkExperiment } from "@/utils/experiments";

const props = defineProps<{
  modelValue: string;
}>();
const { modelValue } = toRefs(props);

const emit = defineEmits(["update:modelValue", "setInputType"]);

const message = ref<string>("No file selected");
const rawInput = ref<string>("");
const inputType = ref<string>("");
const experimentJson = ref<any>(null);
const isFileReadable = ref<boolean>(false);
const isFileValidExperiment = ref<boolean>(false);
const dropZoneStatus = ref<string>("");

const messageClassObject = computed(() => ({
  "experimentImportUpload__info--error":
    rawInput.value !== "" && (!isFileValidExperiment.value || !isFileReadable),
  "experimentImportUpload__info--ok":
    rawInput.value !== "" && isFileValidExperiment.value && isFileReadable,
}));

const handleExperimentFile = (data: DataTransfer) => {
  let file: File | null = null;
  if (data.items) {
    // Use DataTransferItemList interface to access the file
    let item = data.items[0];
    // If dropped items aren't files, reject them
    if (item.kind === "file") {
      file = item.getAsFile();
      message.value = `Selected file: ${file!.name}`;
    }
  } else {
    // Use DataTransfer interface to access the file
    file = [...data.files][0];
    message.value = `Selected file: ${file!.name}`;
  }
  if (file !== null) {
    dropZoneStatus.value = "has-file";
    var reader = new FileReader();
    reader.onload = function () {
      let result = reader.result;
      if (result !== null) {
        rawInput.value = result as string;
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
          let check: string = checkExperiment(experimentJson.value);
          if (check === "") {
            isFileValidExperiment.value = true;
          } else {
            isFileValidExperiment.value = false;
            message.value += ` is not a valid Chaos Toolkit experiment: ${check}.`;
            dropZoneStatus.value = "has-error";
          }
        }
      } else {
        isFileValidExperiment.value = false;
        message.value += " is not valid JSON";
        dropZoneStatus.value = "has-error";
      }
    };
    reader.readAsText(file);
  }
};

// Emit to parent when there's a change
watch(isFileValidExperiment, async () => {
  if (isFileValidExperiment.value) {
    emit("update:modelValue", JSON.stringify(experimentJson.value));
    emit("setInputType", inputType.value);
  } else {
    emit("update:modelValue", "");
    emit("setInputType", "");
  }
});
</script>

<style lang="scss" scoped>
.experimentImportUpload {
  display: flex;
  flex-direction: column;
  flex-grow: 1;

  p {
    margin: 0;
  }

  &__info {
    margin: 0;

    color: var(--text-color-dim);
    font-size: 1.4rem;

    &--error {
      color: var(--statusColor-ko);
    }

    &--ok {
      color: var(--statusColor-ok);
    }
  }

  &__submit {
    margin-top: 2.4rem;
  }
}
</style>
