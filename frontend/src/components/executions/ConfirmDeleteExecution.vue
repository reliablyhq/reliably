<template>
  <p>You are about to delete an execution. This action cannot be undone.</p>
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
import { deleteExecution } from "@/stores/executions";

const props = defineProps<{
  id: string;
  exp: string;
  inPlace?: boolean;
}>();
const { id, exp, inPlace } = toRefs(props);

const confirmation = ref<string>("");

const emit = defineEmits<{
  (e: "cancel"): void;
}>();
const cancel = () => {
  emit("cancel");
};

const proceed = async () => {
  await deleteExecution(id.value, exp.value);
  if (inPlace?.value !== undefined && !inPlace.value) {
    window.location.replace("/executions");
  }
};
</script>

<style lang="scss" scoped>
.button + .button {
  margin-left: var(--space-small);
}
</style>
