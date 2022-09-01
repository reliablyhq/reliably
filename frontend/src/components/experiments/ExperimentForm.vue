<template>
  <div>This will be a form to create a new experiment.</div>
  <div>Is the Vue component mounted? {{ isMounted }}</div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";

const isMounted = ref(false);

onMounted(async () => {
  isMounted.value = true;
});
</script>
