<template>
  <p>You are about to delete an experiment. This action cannot be undone.</p>
  <p>Deleting an experiment will also delete all associated executions.</p>
  <p>Type 'DELETE' to proceed.</p>
  <form class="form">
    <div class="inputWrapper">
      <label for="confirmDelete"></label>
      <input
        type="text"
        id="confirmDelete"
        name="confirmDelete"
        v-model="confirmation"
      />
    </div>
    <div class="inputWrapper">
      <button @click.prevent="cancel" class="button">Cancel</button>
      <button
        @click.prevent="proceed"
        class="button button--destructive"
        :disabled="confirmation !== 'DELETE'"
      >
        Delete
      </button>
    </div>
  </form>
</template>

<script setup lang="ts">
import { toRefs, ref } from "vue";
import { deleteExperiment } from "@/stores/experiments";

const props = defineProps<{
  id: string;
}>();
const { id } = toRefs(props);

const confirmation = ref<string>("");

const emit = defineEmits<{
  (e: "cancel"): void;
}>();

const cancel = () => {
  emit("cancel");
};

const proceed = async () => {
  await deleteExperiment(id.value);
  window.location.replace("/experiments");
};
</script>

<style lang="scss" scoped>
.button + .button {
  margin-left: var(--space-small);
}
</style>
