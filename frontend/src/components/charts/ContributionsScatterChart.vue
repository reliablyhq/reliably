<template>
  <div class="executionsScatter">
    <Line :chart-data="chartData" :chart-options="chartOptions" />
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

import dayjs from "dayjs";

import * as ChartImport from "chart.js";
import "chartjs-adapter-dayjs-3";
import { Line } from "vue-chartjs";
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
if (typeof window !== "undefined") {
  (async () => {
    const { default: zoomPlugin } = await import("chartjs-plugin-zoom");
    Chart.register(zoomPlugin);
  })();
}

Chart.register(
  Title,
  Tooltip,
  Legend,
  LinearScale,
  TimeScale,
  PointElement,
  LineElement
);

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

const chartData = ref({
  // labels: [
  //   "2022-09-20T21:43:47.237941",
  //   "2022-09-20T22:43:47.237941",
  //   "2022-09-20T23:43:47.237941",
  //   "2022-09-21T21:43:47.237941",
  //   "2022-09-22T21:43:47.237941",
  //   "2022-10-20T21:43:47.237941",
  //   "2022-11-20T21:43:47.237941",
  //   "2022-11-20T22:43:47.237941",
  //   "2022-11-20T22:45:47.237941",
  //   "2022-11-22T21:43:47.237941",
  //   "2022-11-22T22:43:47.237941",
  // ],
  labels: [],
  // datasets: [
  //   {
  //     label: "Availability",
  //     backgroundColor: colorsCerulean[2],
  //     borderColor: colorsCerulean[2],
  //     pointRadius: 6,
  //     pointHoverRadius: 8,
  //     data: [0, 2, 3, 1, 2, 3, 0, 1, 3, 2, 3, 1],
  //   },
  //   {
  //     label: "Latency",
  //     backgroundColor: colorsRose[2],
  //     borderColor: colorsRose[2],
  //     pointRadius: 6,
  //     pointHoverRadius: 8,
  //     data: [1, 2, 3, 0, 1, 1, 1, 2, 3, 0, 1],
  //   },
  //   {
  //     label: "Performance",
  //     backgroundColor: colorsMagma[2],
  //     borderColor: colorsMagma[2],
  //     pointRadius: 6,
  //     pointHoverRadius: 8,
  //     data: [0, 1, 3, 2, 1, 2, 2, 1, 0, 3, 3],
  //   },
  //   {
  //     label: "Security",
  //     backgroundColor: colorsPurple[2],
  //     borderColor: colorsPurple[2],
  //     pointRadius: 6,
  //     pointHoverRadius: 8,
  //     data: [1, 2, 0, 1, 1, 3, 0, 0, 1, 2, 3],
  //   },
  //   {
  //     label: "Other Contribution",
  //     backgroundColor: colorsCerulean[4],
  //     borderColor: colorsCerulean[4],
  //     pointRadius: 6,
  //     pointHoverRadius: 8,
  //     data: [1, 1, 1, 2, 0, 3, 3, 2, 2, 1, 2],
  //   },
  // ],
  datasets: [],
});

const startingPoint: string = dayjs(
  chartData.value.labels[chartData.value.labels.length - 1]
)
  .subtract(6, "days")
  .startOf("day")
  .format("YYYY-MM-DD HH:mm:ss");
const endingPoint: string = dayjs(
  chartData.value.labels[chartData.value.labels.length - 1]
)
  .endOf("day")
  .format("YYYY-MM-DD HH:mm:ss");

// async function getData(): Promise<void> {
//   await loadExePerExp(experimentId.value);
//   exeStore.value.labels.forEach((l) => {
//     chartData.value.labels.push(shortenUuid(l));
//   });
//   exeStore.value.datasets.forEach((d, index) => {
//     const obj = {
//       label: d.name,
//       data: [...d.data],
//       stack: d.stack,
//       backgroundColor: setBackgroundColor(
//         d as SeriesExecutionsPerExperimentDataset,
//         index
//       ),
//     };
//     chartData.value.datasets.push(obj);
//   });
// }

// function setBackgroundColor(
//   d: SeriesExecutionsPerExperimentDataset,
//   index: number
// ): string {
//   let color: string = "";
//   let where: string = hasProp(d, "loc") ? d.loc! : d.name;
//   let i: number = hasProp(d, "loc") ? index % 6 : 3;

//   if (where === "ssh-before") {
//     color = colorsCerulean[i];
//   } else if (where === "method") {
//     color = colorsRose[i];
//   } else if (where === "ssh-after") {
//     color = colorsMagma[i];
//   } else if (where === "rollbacks") {
//     color = colorsPurple[i];
//   }
//   return color;
// }

const chartOptions = ref({
  type: "line",
  showLine: false, // disable for all datasets
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    x: {
      type: "time",
      time: {
        unit: "day",
        displayFormats: {
          day: "DD MMM.",
        },
      },
      min: startingPoint,
      max: endingPoint,
      ticks: {
        align: "center",
        labelOffset: 84,
      },
    },
    y: {
      ticks: {
        beginAtZero: true,
        min: 0,
        max: 3,
        callback: function (value: number) {
          if (!Number.isInteger(value)) {
            return null;
          } else {
            if (value === 3) {
              return "High";
            } else if (value === 2) {
              return "Medium";
            } else if (value === 1) {
              return "Low";
            } else {
              return "None";
            }
          }
        },
      },
    },
  },
  plugins: {
    legend: {
      display: true,
      labels: {
        usePointStyle: true,
        pointStyle: "circle",
      },
    },
    zoom: {
      zoom: {
        wheel: {
          enabled: false,
        },
        pinch: {
          enabled: false,
        },
      },
      pan: {
        enabled: true,
        mode: "x",
        threshold: 10,
      },
    },
  },
});

onMounted(() => {
  isLoading.value = true;
  // getData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.executionsStack {
  height: 44rem;
  padding: var(--space-small);

  background-color: var(--section-background);
  border-radius: var(--border-radius-s);
}
</style>
