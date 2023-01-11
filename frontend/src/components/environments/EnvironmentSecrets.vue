<template>
  <ul class="environmentSecrets tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell">Name or Path</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <li v-for="(s, index) in secrets" :key="index" class="tableList__row">
      <div class="tableList__cell environmentSecrets__name">
        {{ pathOrEnv(s) }}
      </div>
      <div class="tableList__cell"></div>
    </li>
  </ul>
</template>

<script setup lang="ts">
import { toRefs } from "vue";
import type { Secret } from "@/types/environments";

import { hasProp } from "@/utils/objects";

const props = defineProps<{
  secrets: Secret[];
}>();
const { secrets } = toRefs(props);

function pathOrEnv(s: Secret): string {
  if (hasProp(s, "path")) {
    return s.path!;
  } else if (hasProp(s, "var_name")) {
    return s.var_name!;
  } else {
    return "";
  }
}
</script>

<style lang="scss">
.environmentSecrets {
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
