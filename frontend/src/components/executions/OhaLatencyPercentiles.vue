<template>
  <div class="ohaLatencyPercentiles">
    <div class="ohaLatencyPercentiles__chart" v-if="!isLoading">
      <Line :chart-data="chartData" :chart-options="chartOptions" />
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";

import { Line } from "vue-chartjs";
import * as ChartImport from "chart.js";

import { toFixedIfNecessary } from "@/utils/numbers";

import type { OhaLatencyPercentiles } from "@/types/oha";
import type { StackBarsChartData } from "@/types/ui-types";

const {
  Chart,
  CategoryScale,
  TimeScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler,
} = ChartImport;

Chart.register(
  CategoryScale,
  TimeScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

const props = defineProps<{
  source: {
    all: OhaLatencyPercentiles;
    successful: OhaLatencyPercentiles;
    notSuccessful: OhaLatencyPercentiles;
  };
}>();

const { source } = toRefs(props);

const isLoading = ref<boolean>(true);
const COLORS: string[] = [
  "#a6f19b",
  "#9beebf",
  "#91ecea",
  "#82cfe3",
  "#72b0d8",
  "#6590da",
  "#556dcf",
  "#7f59db",
  "#a84ec4",
];

const chartData = ref<StackBarsChartData>({
  labels: ["Successfull Requests", "Failed Requests", "All Requests"],
  datasets: [],
});

const chartOptions = ref({
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      position: "right",
    },
  },
  scales: {
    y: {
      min: 0,
      title: {
        display: true,
        text: "Latency (in seconds)",
      },
    },
  },
});

function setData() {
  const keys: (keyof OhaLatencyPercentiles)[] = (
    Object.keys(source.value.all) as (keyof OhaLatencyPercentiles)[]
  ).sort();
  // const dataKeys: ["all", "successful", "notSuccessful"] = [
  //   "all",
  //   "successful",
  //   "notSuccessful",
  // ];

  keys.forEach((k, index) => {
    // const orderedKeys = Object.keys(source.value[d]).sort();
    // const goodBound = Math.ceil(orderedKeys.length / 4);
    // const badBound = orderedKeys.length - goodBound;
    // let counter: number = 1;
    let dataset = {
      label: k,
      fill: true,
      backgroundColor: COLORS[index],
      borderColor: COLORS[index],
      data: [
        source.value.successful[k],
        source.value.notSuccessful[k],
        source.value.all[k],
      ],
    };
    chartData.value.datasets.push(dataset);
  });
}

// function updateChartData() {
//   if (dataType.value === "all") {
//     chartData.value = chartDataAll.value;
//   } else if (dataType.value === "successful") {
//     chartData.value = chartDataSuccessfull.value;
//   } else if (dataType.value === "notSuccessful") {
//     chartData.value = chartDataNotSuccessfull.value;
//   }
// }

onMounted(() => {
  isLoading.value = true;
  setData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.ohaLatencyPercentiles {
  &__chart {
    margin-top: var(--space-medium);
    max-height: 40rem;
  }
}
</style>
