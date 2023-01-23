<template>
  <div class="executionsMatrix">
    <Matrix :chartData="storedData" :options="options" />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";

import { useStore } from "@nanostores/vue";
import { executionsForMatrix, loadContributionsData } from "@/stores/series";

import * as ChartImport from "chart.js";
import { MatrixController, MatrixElement } from "chartjs-chart-matrix";
import { generateChart } from "vue-chartjs";
import "chartjs-adapter-dayjs-3";
const {
  Chart,
  Title,
  Tooltip,
  Legend,
  LinearScale,
  TimeScale,
  PointElement,
  LineElement,
} = ChartImport;

Chart.register(
  Title,
  Tooltip,
  Legend,
  LinearScale,
  TimeScale,
  PointElement,
  LineElement,
  // MatrixController,
  MatrixElement
);

const Matrix = generateChart("MatrixChart", "matrix", MatrixController);

const isLoading = ref<boolean>(true);
const storedData = useStore(executionsForMatrix);

// const chartData = computed(() => {
//   return {
//     datasets: [],
//   };
// });

const scales = {
  y: {
    type: "time",
    offset: true,
    time: {
      unit: "day",
      round: "day",
      isoWeekday: 1,
      parser: "i",
      displayFormats: {
        day: "iiiiii",
      },
    },
    reverse: true,
    position: "right",
    ticks: {
      maxRotation: 0,
      autoSkip: true,
      padding: 1,
      font: {
        size: 9,
      },
    },
    grid: {
      display: false,
      drawBorder: false,
      tickLength: 0,
    },
  },
  x: {
    type: "time",
    position: "bottom",
    offset: true,
    time: {
      unit: "week",
      round: "week",
      isoWeekday: 1,
      displayFormats: {
        week: "MMM dd",
      },
    },
    ticks: {
      maxRotation: 0,
      autoSkip: true,
      font: {
        size: 9,
      },
    },
    grid: {
      display: false,
      drawBorder: false,
      tickLength: 0,
    },
  },
};

const options = {
  aspectRatio: 5,
  plugins: {
    legend: false,
    tooltip: {
      displayColors: false,
      callbacks: {
        title() {
          return "";
        },
        label(context: any) {
          const v = context.dataset.data[context.dataIndex];
          return ["d: " + v.d, "v: " + v.v.toFixed(2)];
        },
      },
    },
  },
  scales: scales,
  layout: {
    padding: {
      top: 10,
    },
  },
};

onMounted(async () => {
  isLoading.value = true;
  await loadContributionsData();
  isLoading.value = false;
});
</script>
