<template>
  <div class="loadTestCharts" v-if="!isLoading">
    <div class="failuresPieChart">
      <Pie
        :chart-data="failuresPieChartData"
        :options="failuresPieChartOptions"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";

import { Pie } from "vue-chartjs";
import * as ChartImport from "chart.js";

import type { ReliablyLoadTestOutput } from "@/types/executions";
import type { PieChartData, SharedChartOptions } from "@/types/ui-types";

const {
  Chart, // Global
  ArcElement, // Pie
  CategoryScale, // Line
  LinearScale, // Line
  PointElement, // Line
  LineElement, // Line
  Tooltip, // Shared
  Legend, // Shared
} = ChartImport;

Chart.register(
  ArcElement,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Legend
);

const props = defineProps<{
  source: ReliablyLoadTestOutput;
}>();
const { source } = toRefs(props);

const isLoading = ref<boolean>(true);

const failuresPieChartData = ref<PieChartData>({
  labels: [],
  datasets: [
    {
      backgroundColor: ["#438458", "#a82921"],
      data: [],
    },
  ],
});
const failuresPieChartOptions: SharedChartOptions = {
  responsive: true,
  maintainAspectRatio: false,
};

function setData() {
  failuresPieChartData.value.labels = ["Successful Requests", "FailedRequests"];
  failuresPieChartData.value.datasets[0].data = [
    source.value.num_requests - source.value.num_failures,
    source.value.num_failures,
  ];
}

onMounted(() => {
  isLoading.value = true;
  setData();
  isLoading.value = false;
});
</script>
