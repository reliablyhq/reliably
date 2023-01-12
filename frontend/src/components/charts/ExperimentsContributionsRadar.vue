<template>
  <div class="contributionsRadar">
    <h2>Experiments Contributions</h2>
    <div class="contributionsRadar__wrapper">
      <Radar :chart-data="chartData" :chart-options="chartOptions" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import type { RadarChartData } from "@/types/ui-types";

import { contributionToString } from "@/utils/contributions";

import { useStore } from "@nanostores/vue";
import { contributionsForExperiments, loadCfExp } from "@/stores/series";

import { Radar } from "vue-chartjs";
import * as ChartImport from "chart.js";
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

const isLoading = ref(true);
const cfExpStore = useStore(contributionsForExperiments);

const chartData = ref<RadarChartData>({
  labels: [],
  datasets: [
    {
      label: "Contribution",
      backgroundColor: "hsla(329,97%,55%,0.2)",
      borderColor: "hsl(329,97%,55%)",
      pointBackgroundColor: "hsl(329,97%,55%)",
      pointBorderColor: "white",
      pointHoverBackgroundColor: "white",
      pointHoverBorderColor: "hsl(329,97%,55%)",
      data: [],
    },
  ],
});

async function getData(): Promise<void> {
  await loadCfExp();
  chartData.value.labels = [...cfExpStore.value.labels];
  chartData.value.datasets[0].data = [...cfExpStore.value.datasets[0].data];
}

const chartOptions = {
  responsive: true,
  scales: {
    r: {
      pointLabels: {
        font: {
          size: 14,
        },
      },
      ticks: {
        display: false,
      },
    },
  },
  fill: true,
  borderWidth: "1",
  plugins: {
    legend: {
      display: false,
    },
    tooltip: {
      displayColors: false,
    },
  },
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
