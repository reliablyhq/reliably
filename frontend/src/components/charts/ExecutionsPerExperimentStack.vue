<template>
  <div class="executionsStack">
    <Bar :chart-data="chartData" :chart-options="chartOptions" />
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";
import type { StackBarsChartData } from "@/types/ui-types";

import { useStore } from "@nanostores/vue";
import { executionsPerExperiment, loadExePerExp } from "@/stores/series";

import { shortenUuid } from "@/utils/strings";

import { Bar } from "vue-chartjs";
import * as ChartImport from "chart.js";
const {
  Chart,
  Title,
  Tooltip,
  Legend,
  // PointElement,
  LinearScale,
  CategoryScale,
  BarElement,
  // Filler,
} = ChartImport;

Chart.register(
  Title,
  Tooltip,
  Legend,
  // PointElement,
  LinearScale,
  CategoryScale,
  BarElement
  // Filler
);

const props = defineProps<{
  experimentId: string;
}>();
const { experimentId } = toRefs(props);

const colors: string[] = [
  "rgb(253, 222, 160)",
  "rgb(254, 190, 133)",
  // "rgb(254, 190, 133)",
  // "rgb(254, 190, 133)",
  // "rgb(240, 96, 93)",
  // "rgb(222, 72, 104)",
  // "rgb(196, 60, 117)",
  // "rgb(168, 50, 125)",
  // "rgb(140, 41, 129)",
  // "rgb(114, 31, 129)",
  // "rgb(87, 21, 126)",
];
const isLoading = ref(true);
const exeStore = useStore(executionsPerExperiment);

const chartData = ref<StackBarsChartData>({
  labels: [],
  datasets: [],
});

async function getData(): Promise<void> {
  await loadExePerExp(experimentId.value);
  // chartData.value.labels = [...exeStore.value.labels];
  exeStore.value.labels.forEach((l) => {
    chartData.value.labels.push(shortenUuid(l));
  });
  // chartData.value.datasets = [...exeStore.value.datasets];
  exeStore.value.datasets.forEach((d, index) => {
    const obj = {
      label: d.name,
      // kind: d.kind,
      // loc: d.loc,
      // stack: d.stack,
      data: [...d.data],
      backgroundColor: colors[index % 2],
    };
    chartData.value.datasets.push(obj);
  });
}

const chartOptions = ref({
  // responsive: true,
  // scales: {
  //   r: {
  //     pointLabels: {
  //       font: {
  //         size: 14,
  //       },
  //     },
  //     ticks: {
  //       display: false,
  //     },
  //   },
  // },
  // fill: true,
  // borderWidth: "1",
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    x: {
      stacked: true,
      //   ticks: {
      //     // callback: function (value: string, index: number, ticks: string[]) {
      //     callback: function (value: any, index: number, ticks: any) {
      //       return "$" + value;
      //     },
      //   },
    },
    y: {
      stacked: true,
    },
  },
  plugins: {
    legend: {
      display: false,
    },
    // tooltip: {
    //   displayColors: false,
    //   // callbacks: {
    //   //   label: function (context: any) {
    //   //     let label = context.formattedValue;
    //   //     let contribution: string = contributionToString(label);
    //   //     return contribution;
    //   //   },
    //   // },
    // },
  },
});

onMounted(() => {
  isLoading.value = true;
  getData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.executionsStack {
  // width: 30rem;
  height: 40rem;
}
</style>
