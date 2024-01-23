<template></template>

<script setup lang="ts">
import { toRefs, ref, computed, watch, onMounted, nextTick } from "vue";

const emit = defineEmits<{
  (e: "go-to-next"): void;
}>();

onMounted(() => {
  emit("go-to-next");
});
</script>
