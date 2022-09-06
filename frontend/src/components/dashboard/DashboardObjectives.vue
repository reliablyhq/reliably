<template>
  <div class="dashboardObjectives">
    <h2>Objectives</h2>
    <DashboardNumbers :numbers="objectives" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import type { DashboardNumber } from "@/types/ui-types";
import DashboardNumbers from "@/components/dashboard/DashboardNumbers.vue";

import { useStore } from "@nanostores/vue";
import { stats, loadStats } from "@/stores/stats";
const statsStore = useStore(stats);

const objectives = computed<DashboardNumber[]>(() => {
  if (statsStore.value.state === "ready") {
    return [
      {
        legend: "",
        value: (statsStore.value.objectives || "-").toString(),
      },
    ];
  } else {
    return [
      {
        legend: "",
        value: "-",
      },
    ];
  }
});

onMounted(async () => {
  await loadStats();
});
</script>

<style lang="scss" scoped>
.dashboardObjectives {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 0 var(--space-medium);

  h2 {
    margin-top: 0;
    margin-bottom: 0;

    font-size: 1.8rem;
    font-weight: 200;
    text-transform: uppercase;
  }
}
</style>
