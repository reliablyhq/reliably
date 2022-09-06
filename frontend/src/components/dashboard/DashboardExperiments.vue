<template>
  <div class="dashboardExperiments">
    <div
      class="dashboardExperiments__section dashboardExperiments__experiments"
    >
      <h2>Experiments</h2>
      <DashboardNumbers :numbers="experiments" />
    </div>
    <div class="dashboardExperiments__section dashboardExperiments__executions">
      <h2>Executions</h2>
      <DashboardNumbers :numbers="executions" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import type { DashboardNumber } from "@/types/ui-types";
import DashboardNumbers from "@/components/dashboard/DashboardNumbers.vue";

import { useStore } from "@nanostores/vue";
import { stats, loadStats } from "@/stores/stats";
const statsStore = useStore(stats);

const experiments = computed<DashboardNumber[]>(() => {
  if (statsStore.value.state === "ready") {
    return [
      {
        legend: "",
        value: statsStore.value.experiments!.toString(),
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

const executions = computed<DashboardNumber[]>(() => {
  let experimentsStats: DashboardNumber[] = [
    {
      legend: "Today",
      value: "-",
    },
    {
      legend: "This week",
      value: "-",
    },
    {
      legend: "This month",
      value: "-",
    },
  ];
  if (statsStore.value.state === "ready") {
    experimentsStats[0].value = (
      statsStore.value.executions!.day || "-"
    ).toString();
    experimentsStats[1].value = (
      statsStore.value.executions!.week || "-"
    ).toString();
    experimentsStats[2].value = (
      statsStore.value.executions!.month || "-"
    ).toString();
  }
  return experimentsStats;
});

onMounted(async () => {
  await loadStats();
});
</script>

<style lang="scss" scoped>
.dashboardExperiments {
  display: grid;
  grid-template-columns: 1fr 3fr;

  &__section {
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

  &__section + &__section {
    border-left: 0.1rem solid var(--section-separator-color);
  }
}
</style>
