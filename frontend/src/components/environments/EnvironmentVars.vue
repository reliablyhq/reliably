<template>
  <ul class="environmentVars tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell">Name</div>
      <div class="tableList__cell">Value</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <li v-for="(v, index) in vars" :key="index" class="tableList__row">
      <div class="tableList__cell environmentVars__name">{{ v.var_name }}</div>
      <div class="tableList__cell">{{ v.value }}</div>
      <div class="tableList__cell"></div>
    </li>
  </ul>
</template>

<script setup lang="ts">
import { toRefs } from "vue";
import type { Var } from "@/types/environments";

const props = defineProps<{
  vars: Var[];
}>();
const { vars } = toRefs(props);
</script>

<style lang="scss">
.environmentVars {
  li > div:first-child {
    width: 40rem;
  }

  &__name {
    color: var(--green-500);
    font-family: var(--monospace-font);
    font-size: 1.4rem;
  }
}
</style>
