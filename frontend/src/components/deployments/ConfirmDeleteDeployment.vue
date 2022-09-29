<template>
  <p>You are about to delete an deployment. This action cannot be undone.</p>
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
import { deleteDeployment } from "@/stores/deployments";

const props = defineProps<{
  id: string;
  inPlace?: boolean;
}>();
const { id, inPlace } = toRefs(props);

const confirmation = ref<string>("");

const emit = defineEmits<{
  (e: "cancel"): void;
}>();
const cancel = () => {
  emit("cancel");
};

const proceed = async () => {
  await deleteDeployment(id.value);
  if (inPlace?.value !== undefined && !inPlace.value) {
    window.location.replace("/plans");
  }
};
</script>

<style lang="scss" scoped>
.button + .button {
  margin-left: var(--space-small);
}
</style>
