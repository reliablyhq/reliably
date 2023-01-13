<template>
  <div class="executionsStack">
    <Bar :chart-data="chartData" :chart-options="chartOptions" />
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";
import type { SeriesExecutionsPerExperimentDataset } from "@/types/series";
import type { StackBarsChartData } from "@/types/ui-types";
import { hasProp } from "@/utils/objects";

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

// const colorsMagma: string[] = [
//   "rgb(253, 222, 160)",
//   "rgb(254, 190, 133)",
//   "rgb(254, 190, 133)",
//   "rgb(254, 190, 133)",
//   "rgb(240, 96, 93)",
//   "rgb(222, 72, 104)",
//   "rgb(196, 60, 117)",
//   "rgb(168, 50, 125)",
//   "rgb(140, 41, 129)",
//   "rgb(114, 31, 129)",
//   "rgb(87, 21, 126)",
// ];
// const colorsViridis: string[] = [
//   "rgb(211, 226, 27)",
//   "rgb(165, 219, 53)",
//   "rgb(122, 209, 81)",
//   "rgb(84, 197, 104)",
//   "rgb(53, 183, 121)",
//   "rgb(32, 168, 132)",
//   "rgb(29, 152, 139)",
//   "rgb(36, 136, 141)",
//   "rgb(43, 120, 141)",
//   "rgb(49, 104, 142)",
//   "rgb(57, 86, 140)",
// ];

// const colorsRose: string[] = [
//   "rgb(255, 221, 216)",
//   "rgb(255, 198, 210)",
//   "rgb(252, 175, 203)",
//   "rgb(248, 152, 196)",
//   "rgb(243, 128, 188)",
//   "rgb(237, 103, 180)",
//   "rgb(230, 74, 171)",
//   "rgb(208, 63, 160)",
//   "rgb(185, 52, 149)",
//   "rgb(161, 43, 139)",
//   "rgb(137, 35, 130)",
// ];

// const colorsCerulean: string[] = [
//   "rgb(201, 241, 227)",
//   "rgb(167, 227, 215)",
//   "rgb(133, 213, 202)",
//   "rgb(108, 197, 192)",
//   "rgb(88, 180, 184)",
//   "rgb(69, 162, 177)",
//   "rgb(48, 145, 170)",
//   "rgb(39, 128, 160)",
//   "rgb(35, 111, 150)",
//   "rgb(32, 93, 139)",
//   "rgb(28, 76, 129)",
// ];

const colorsCerulean = [
  "rgb(174, 218, 225)",
  "rgb(139, 201, 212)",
  "rgb(104, 185, 199)",
  "rgb(69, 169, 186)",
  "rgb(34, 153, 173)",
  "rgb(2, 136, 159)",
];

const colorsRose = [
  "rgb(252, 215, 234)",
  "rgb(251, 198, 224)",
  "rgb(250, 180, 215)",
  "rgb(248, 163, 206)",
  "rgb(247, 146, 197)",
  "rgb(243, 129, 186)",
];

const colorsMagma = [
  "rgb(254, 215, 184)",
  "rgb(254, 197, 154)",
  "rgb(253, 180, 123)",
  "rgb(253, 162, 93)",
  "rgb(252, 145, 62)",
  "rgb(249, 128, 34)",
];

const colorsPurple = [
  "rgb(247, 181, 235)",
  "rgb(243, 149, 227)",
  "rgb(239, 117, 218)",
  "rgb(236, 85, 209)",
  "rgb(232, 53, 201)",
  "rgb(227, 23, 191)",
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
      stack: d.stack,
      backgroundColor: setBackgroundColor(
        d as SeriesExecutionsPerExperimentDataset,
        index
      ),
    };
    chartData.value.datasets.push(obj);
  });
}

function setBackgroundColor(
  d: SeriesExecutionsPerExperimentDataset,
  index: number
): string {
  console.log("setting color");
  let color: string = "";
  let where: string = hasProp(d, "loc") ? d.loc! : d.name;
  let i: number = hasProp(d, "loc") ? index % 6 : 3;

  if (where === "ssh-before") {
    color = colorsCerulean[i];
  } else if (where === "method") {
    color = colorsRose[i];
  } else if (where === "ssh-after") {
    color = colorsMagma[i];
  } else if (where === "rollbacks") {
    color = colorsPurple[i];
  }
  console.log("color set to", color);
  return color;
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
