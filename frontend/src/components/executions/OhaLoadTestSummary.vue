<template>
  <div class="ohaSummary">
    <div class="ohaSummary__chart" v-if="!isLoading">
      <div>
        <Bar :chart-data="chartData" :options="chartOptions" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";

import type { OhaSummary } from "@/types/oha";

import { Bar } from "vue-chartjs";
import * as ChartImport from "chart.js";

import type { StackBarsChartData } from "@/types/ui-types";

const {
  Chart, // Global
  CategoryScale, // Bar
  LinearScale, // Bar
  BarElement, // Bar
  Tooltip, // Shared
  Legend, // Shared
} = ChartImport;

Chart.register(CategoryScale, LinearScale, BarElement, Tooltip, Legend);

const props = defineProps<{
  source: OhaSummary;
}>();
const { source } = toRefs(props);

const isLoading = ref<boolean>(true);

const chartData = ref<StackBarsChartData>({
  labels: [],
  datasets: [
    {
      label: "Number of requests per response duration",
      backgroundColor: [
        "hsl(42, 72%, 54%)",
        "hsl(120, 42%, 53%)",
        "hsl(209, 82%, 57%)",
      ],
      data: [],
    },
  ],
});

const chartOptions = ref({
  responsive: true,
  maintainAspectRatio: false,
});

function setData() {
  chartData.value.datasets[0].data.push(
    ...[source.value.slowest, source.value.fastest, source.value.average]
  );
}

onMounted(() => {
  isLoading.value = true;
  setData();
  isLoading.value = false;
  console.log("mounted");
});
</script>
