<template>
  <p>Enter a new value for secret {{ type }}. This action cannot be undone.</p>
  <p>Type 'DELETE' to proceed.</p>
  <form class="form">
    <div class="inputWrapper">
      <label for="confirmDelete"></label>
      <textarea
        v-if="isSecretPath"
        id="newValue"
        name="newValue"
        :placeholder="`Paste new file content`"
        v-model="newValue"
      />
      <input
        v-else
        type="text"
        id="newValue"
        name="newValue"
        :placeholder="`New ${type} value`"
        v-model="newValue"
      />
    </div>
    <div class="inputWrapper">
      <button @click.prevent="cancel" class="button">Cancel</button>
      <button
        @click.prevent="proceed"
        class="button button--creative"
        :disabled="newValue === ''"
      >
        Delete
      </button>
    </div>
  </form>
</template>

<script setup lang="ts">
import { toRefs, ref, computed } from "vue";
import type { Secret, Var } from "@/types/environments";
import {
  deleteEnvironmentSecretVar,
  fetchEnvironment,
} from "@/stores/environments";

const props = defineProps<{
  target: Secret | Var;
  type: "secret" | "variable";
  env: string;
}>();
const { target, type, env } = toRefs(props);

const newValue = ref<string>("");
const isSecretPath = computed<boolean>(() => {
  if (type.value === "secret" && (target.value as Secret).path !== undefined) {
    return true;
  } else {
    return false;
  }
});

const emit = defineEmits<{
  (e: "close"): void;
}>();
const cancel = () => {
  emit("close");
};

const proceed = async () => {
  let payload: Secret | Var | null = null;
  if (type.value === "secret") {
    if (isSecretPath) {
      payload = {
        key: (target.value as Secret).key,
        path: (target.value as Secret).path,
        value: (target.value as Secret).value,
      };
    } else {
      payload = {
        key: (target.value as Secret).key,
        var_name: (target.value as Secret).var_name,
        value: (target.value as Secret).value,
      };
    }
  }
  let s: boolean = await deleteEnvironmentSecretVar(key, type.value, env.value);
  if (s) {
    await fetchEnvironment(env.value);
    emit("close");
  } else {
    emit("close");
  }
};
</script>

<style lang="scss" scoped>
.button + .button {
  margin-left: var(--space-small);
}
</style>
