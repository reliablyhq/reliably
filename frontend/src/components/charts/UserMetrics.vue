<template>
  <div class="contributionsRadar">
    <h2>Execution per user</h2>
    <p v-if="!hasContributions">
      This experiment doesn't declare contributions.
    </p>
    <div v-else class="contributionsRadar__wrapper">
      <Radar :chart-data="chartData" :chart-options="chartOptions" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, onMounted } from "vue";
import type { ChartData } from "@/types/ui-types";

import { contributionToString } from "@/utils/contributions";

import { Radar } from "vue-chartjs";
import * as ChartImport from "chart.js";
import type { SeriesMetrics } from "@/types/series";
const {
  Chart,
  Title,
  Tooltip,
  Legend,
  PointElement,
  RadialLinearScale,
  LineElement,
  Filler,
} = ChartImport;

Chart.register(
  Title,
  Tooltip,
  Legend,
  PointElement,
  RadialLinearScale,
  LineElement,
  Filler
);

const props = defineProps<{
  metrics: SeriesMetrics | undefined;
}>();
const { metrics } = toRefs(props);

const isLoading = ref(true);

const pieData = ref<ChartData>({
  labels: [],
  datasets: [
    {
      backgroundColor: [],
      data: [],
    },
  ],
});

const getData = () => {
  if (contributions.value !== undefined) {
    const labels = Object.keys(contributions.value);
    let d: number[] = [];
    let l: string[] = [];
    labels.forEach((label) => {
      let contribution = contributions.value![label] as string;

      if (contribution === "none") {
        d.push(0);
        l.push(label);
      } else if (contribution === "low") {
        d.push(1);
        l.push(label);
      } else if (contribution === "medium") {
        d.push(2);
        l.push(label);
      } else if (contribution === "high") {
        d.push(3);
        l.push(label);
      }
    });
    chartData.value.datasets[0].data = d;
    chartData.value.labels = l;
  }
};

const chartOptions = {
  responsive: true,
  maintainAspectRatio: false,
};

onMounted(() => {
  isLoading.value = true;
  getData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.contributionsRadar {
  width: 30rem;

  h2 {
    margin-top: 0;
    margin-bottom: 0;
  }

  &__wrapper {
    height: 30rem;
  }
}
</style>
