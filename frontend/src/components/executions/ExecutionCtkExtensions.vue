<template>
  <ul class="extensionsList">
    <li v-for="e in extensions" :key="e.name">
      {{ e.name }} <span>{{ e.version }}</span>
    </li>
  </ul>
</template>

<script setup lang="ts">
import { toRefs } from "vue";

import type { ExecutionExtension } from "@/types/executions";

const props = defineProps<{
  extensions: ExecutionExtension[];
}>();

const { extensions } = toRefs(props);
</script>

<style lang="scss">
.extensionsList {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space-small);
  padding: var(--space-small);

  background-color: var(--section-background);
  border-radius: var(--border-radius-s);
  list-style: none;

  li {
    padding-right: var(--space-medium);

    span {
      color: var(--text-color-dim);
    }
  }
}
</style>
