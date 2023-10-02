<template>
  <div class="userMetrics">
    <p v-if="!hasData">We don't have this data yet.</p>
    <div v-else class="userMetrics__wrapper">
      <Pie
        v-if="displayedChart === 'total'"
        :chart-data="pieData"
        :chart-options="pieOptions"
      />
      <Bar
        v-if="displayedChart === 'week'"
        :chart-data="barData"
        :chart-options="barOptions"
      />
    </div>
    <div class="userMetrics__controls">
      <button
        @click.prevent="displayTotal"
        class="pill"
        :class="{ 'pill--active': displayedChart === 'total' }"
      >
        All time
      </button>
      <button
        @click.prevent="displayWeek"
        class="pill"
        :class="{ 'pill--active': displayedChart === 'week' }"
      >
        Last week
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, onMounted } from "vue";
import { useStore } from "@nanostores/vue";
import { Pie, Bar } from "vue-chartjs";
import * as ChartImport from "chart.js";
import dayjs from "dayjs";

import { metrics, loadMetrics } from "@/stores/series";
import type { ChartData, StackBarsChartData } from "@/types/ui-types";
import type { SeriesMetrics } from "@/types/series";

const {
  Chart,
  Tooltip,
  Legend,
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale,
} = ChartImport;

Chart.register(
  Tooltip,
  Legend,
  ArcElement,
  BarElement,
  CategoryScale,
  LinearScale
);

// const props = defineProps<{
//   metrics: SeriesMetrics | undefined;
// }>();
// const { metrics } = toRefs(props);

const isMounting = ref<boolean>(true);
const hasData = ref<boolean>(false);
const storedData = useStore(metrics);
// const isLoading = computed(() => {
//   return (
//     isMounting.value ||
//     storedData.value.state === "empty" ||
//     storedData.value.state === "loading"
//   );
// });

// const isLoading = ref(true);
// const hasTotalData = computed<boolean>(() => {
//   if (metrics.value === undefined) {
//     return false;
//   } else {
//     return metrics.value.distribution.per_user.total.length > 0;
//   }
// });

const pieData = ref<ChartData>({
  labels: [],
  datasets: [
    {
      backgroundColor: [],
      data: [],
    },
  ],
});

const barData = ref<StackBarsChartData>({
  labels: [],
  datasets: [],
});

const COLORS: string[] = [
  "#488f31",
  "#6aaa96",
  "#aecdc2",
  "#f1f1f1",
  "#f0b8b8",
  "#e67f83",
  "#de425b",
];

async function getData(): Promise<void> {
  await loadMetrics();
  if (storedData.value.distributions.per_user.total.length === 0) {
    hasData.value = false;
  } else {
    hasData.value = true;
    const pData = storedData.value.distributions.per_user.total;
    pData.forEach((set, index) => {
      pieData.value.labels.push(set.username);
      (pieData.value.datasets[0].backgroundColor as string[]).push(
        COLORS[index % 7]
      );
      pieData.value.datasets[0].data.push(set.count);
    });
    const bData = storedData.value.distributions.per_user.current_week;
    let labels: string[] = ["S", "M", "T", "W", "T", "F", "S"];
    const today = dayjs().day();
    const movedDays = labels.slice(0, today + 1);
    labels.splice(0, today + 1);
    labels.push(...movedDays);
    barData.value.labels = labels;
    let counter: number = 0;
    let internalData: {
      [key: string]: {
        label: string;
        data: number[];
        backgroundColor: string;
      };
    } = {};
    bData.forEach((entry) => {
      const user = entry.user_id;
      if (!internalData[user]) {
        internalData[user] = {
          label: entry.username,
          data: [0, 0, 0, 0, 0, 0, 0],
          backgroundColor: COLORS[counter % 7],
        };
        console.log(counter);
        console.log(counter % 7);
        console.log(COLORS[counter % 7]);
        console.log(typeof COLORS[counter % 7]);
        counter++;
      }
      const index = dayjs(entry.started_on).day() - movedDays.length;
      internalData[user].data[index]++;
    });
    Object.keys(internalData).forEach((user) => {
      barData.value.datasets.push(internalData[user]);
    });
    console.log(barData.value);
  }
}

const displayedChart = ref<string>("total");
function displayTotal() {
  displayedChart.value = "total";
}
function displayWeek() {
  displayedChart.value = "week";
}

// function buildTotalData() {
//   if (metrics.value !== undefined) {
//     const data = metrics.value.distribution.per_user.total;
//     data.forEach((set, index) => {
//       pieData.value.labels.push(set.username);
//       (pieData.value.datasets[0].backgroundColor as string[]).push(
//         COLORS[index % 8]
//       );
//       pieData.value.datasets[0].data.push(set.count);
//     });
//   }
// }

const pieOptions = {
  responsive: true,
  maintainAspectRatio: false,
  plugins: {
    legend: {
      display: false,
    },
  },
};

const barOptions = ref({
  responsive: true,
  maintainAspectRatio: false,
  scales: {
    x: {
      stacked: true,
    },
    y: {
      stacked: true,
      ticks: {
        stepSize: 1,
      },
    },
  },
  plugins: {
    legend: {
      display: false,
    },
  },
});

onMounted(async () => {
  isMounting.value = true;
  await getData();
  isMounting.value = false;
});
</script>

<style lang="scss" scoped>
.userMetrics {
  margin-top: var(--space-small);
  &__wrapper {
    height: 30rem;
    // width: calc(100% - 2 * var(--space-small));

    :deep(canvas) {
      max-width: 100%;
    }
  }

  &__controls {
    display: flex;
    justify-content: center;
    gap: var(--space-small);
  }
}
</style>
