<template>
  <dl class="dashboardNumbers">
    <div
      v-for="(number, index) in numbers"
      :key="index"
      class="dashboardNumbers__item"
    >
      <dt class="dashboardNumbers__legend">{{ number.legend }}</dt>
      <dd class="dashboardNumbers__value">{{ number.value }}</dd>
    </div>
  </dl>
</template>

<script setup lang="ts">
import { toRefs } from "vue";
import type { DashboardNumber } from "@/types/ui-types";

const props = defineProps<{
  numbers: DashboardNumber[];
}>();
const { numbers } = toRefs(props);
</script>

<style lang="scss" scoped>
.dashboardNumbers {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(20rem, 1fr));
  width: 100%;

  &__item {
    display: flex;
    flex-direction: column-reverse;

    text-align: center;
  }

  &__legend {
    color: var(--text-color-dim);
    font-size: 1.4rem;
    text-transform: uppercase;
  }

  &__value {
    margin: 0;

    font-size: 4.8rem;
    // font-variant-numeric: tabular-nums;
    font-weight: 700;
  }
}
</style>
