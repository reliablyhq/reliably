<template>
  <div class="experimentImportUpload">
    <DropZone @files-dropped="handleExperimentFile">
      <p>Drag and drop an experiment JSON file</p>
    </DropZone>
    <p class="experimentImportUpload__info" :class="messageClassObject">
      {{ message }}
    </p>
    <div class="experimentImportUpload__submit">
      <button
        @click="importFromJson"
        class="button button--primary"
        :disabled="isImportDisabled"
      >
        Import
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";

import DropZone from "@/components/_ui/DropZone.vue";

import { isStringAJsonExperiment } from "@/utils/strings";
import { importExperiment } from "@/stores/experiments";

const message = ref<string>("No file selected");
const experimentJson = ref<string>("");
const isFileValidJson = ref<boolean>(false);
const isImportDisabled = ref<boolean>(true);

const messageClassObject = computed(() => ({
  "experimentImportUpload__info--error":
    experimentJson.value !== "" && !isFileValidJson.value,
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
    var reader = new FileReader();
    reader.onload = function () {
      let result = reader.result;
      if (result !== null) {
        experimentJson.value = result as string;
        if (isStringAJsonExperiment(experimentJson.value)) {
          isImportDisabled.value = false;
        } else {
          message.value += " is not valid JSON";
        }
      }
    };
    reader.readAsText(file);
  }
};

const importFromJson = async () => {
  let e: string = `{experiment: ${experimentJson.value}}`;
  await importExperiment(e);
};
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
  }

  &__submit {
    margin-top: var(--space-small);
  }
}
</style>
