<template>
  <ul class="dependenciesList">
    <li v-for="d in dependencies" :key="d.name">
      {{ d.name }} <span>{{ d.version }}</span>
    </li>
  </ul>
</template>

<script setup lang="ts">
import { toRefs } from "vue";

import type { ExecutionDependency } from "@/types/executions";

const props = defineProps<{
  dependencies: ExecutionDependency[];
}>();

const { dependencies } = toRefs(props);
</script>

<style lang="scss">
.dependenciesList {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space-small);
  padding: var(--space-small);

  background-color: var(--section-background);
  border-radius: var(--border-radius-s);
  list-style: none;

  @media print {
    display: block;
    list-style: disc;
  }

  li {
    padding-right: var(--space-medium);

    span {
      color: var(--text-color-dim);
    }
  }
}
</style>
