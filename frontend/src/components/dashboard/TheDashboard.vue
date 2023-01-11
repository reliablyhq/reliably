<template>
  <div class="container">
    <div class="dashboard">
      <section class="dashboardItem">
        <DashboardContributionsRadar client:load />
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import DashboardContributionsRadar from "@/components/charts/DashboardContributionsRadar.vue";
import { ref, onMounted } from "vue";
import EmptyDashboard from "@/components/dashboard/EmptyDashboard.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";

// import { useStore } from "@nanostores/vue";
// import { stats, loadStats } from "@/stores/stats";
// const statsStore = useStore(stats);

// const isLoading = ref<boolean>(true);
// const hasExperiments = ref<boolean>(false);
// const hasExecutions = ref<boolean>(false);

// onMounted(async () => {
//   await loadStats();
//   if (
//     statsStore.value.experiments !== null &&
//     statsStore.value.experiments > 0
//   ) {
//     hasExperiments.value = true;
//     if (
//       statsStore.value.executions !== null &&
//       statsStore.value.executions.month !== null &&
//       statsStore.value.executions.month > 0
//     ) {
//       hasExecutions.value = true;
//     }
//   }
//   isLoading.value = false;
// });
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
