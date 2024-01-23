<template>
  <div><strong>HERE IS A PLACEHOLDER</strong></div>
  <div>{{ item }}</div>
</template>

<script setup lang="ts">
import { onMounted, toRefs } from "vue";

import type { UiScenarioActivity } from "@/types/scenarios";

const props = defineProps<{
  item: UiScenarioActivity;
}>();

const { item } = toRefs(props);

const emit = defineEmits<{
  (e: "go-to-next"): void;
}>();

onMounted(() => {
  console.log(`Force go-to-next for item ${item.value.name}`);
  emit("go-to-next");
});
</script>
