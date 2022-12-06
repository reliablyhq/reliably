<template>
  <div class="container">
    <LoadingPlaceholder v-if="isLoading" />
    <div v-else-if="hasExecutions" class="dashboard">
      <section class="dashboardItem dashboardItem--wide">
        <DashboardExperiments client:load />
      </section>
      <section class="dashboardItem">
        <DashboardObjectives client:load />
      </section>
    </div>
    <EmptyDashboard
      v-else-if="hasExperiments"
      reason="noExecutions"
      client:load
    />
    <EmptyDashboard v-else reason="noExperiments" client:load />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import DashboardExperiments from "@/components/dashboard/DashboardExperiments.vue";
import DashboardObjectives from "@/components/dashboard/DashboardObjectives.vue";
import EmptyDashboard from "@/components/dashboard/EmptyDashboard.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";

import { useStore } from "@nanostores/vue";
import { stats, loadStats } from "@/stores/stats";
const statsStore = useStore(stats);

const isLoading = ref<boolean>(true);
const hasExperiments = ref<boolean>(false);
const hasExecutions = ref<boolean>(false);

onMounted(async () => {
  await loadStats();
  if (
    statsStore.value.experiments !== null &&
    statsStore.value.experiments > 0
  ) {
    hasExperiments.value = true;
    if (
      statsStore.value.executions !== null &&
      statsStore.value.executions.month !== null &&
      statsStore.value.executions.month > 0
    ) {
      hasExecutions.value = true;
    }
  }
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.dashboard {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: var(--space-medium);

  .dashboardItem {
    padding: var(--space-small) 0;

    background-color: var(--section-background);
    border-radius: var(--border-radius-s);
    &--wide {
      grid-column: 1 / span 4;
    }
  }
}
</style>
