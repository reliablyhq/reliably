<template>
  <div class="experimentImportPaste">
    <form class="form">
      <fieldset>
        <div class="inputWrapper">
          <label class="screen-reader-text" for="jsonInput">
            Paste the content of your experiment JSON file
          </label>
          <textarea
            name="jsonInput"
            id="jsonInput"
            wrap="off"
            v-model="jsonInput"
          ></textarea>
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
import { ref, computed } from "vue";
import { importExperiment } from "@/stores/experiments";
import { isStringSerializedJson } from "@/utils/strings";

const jsonInput = ref<string>("");

const isImportDisabled = computed<boolean>(() => {
  return jsonInput.value === "" || !isStringSerializedJson(jsonInput.value);
});

const importFromJson = async () => {
  let e: string = `{experiment: ${jsonInput.value}}`;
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
}
</style>
