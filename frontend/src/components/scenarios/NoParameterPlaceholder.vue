<template></template>

<script setup lang="ts">
import { onMounted } from "vue";

const emit = defineEmits<{
  (e: "go-to-next"): void;
}>();

onMounted(() => {
  console.log("Force go-to-next");
  emit("go-to-next");
});
</script>
