<template>
  <!-- <div v-if="isLoading">Loading</div>
  <div v-else class="executionsMatrix">
    <Matrix :chartData="storedData" :options="options" />
  </div> -->
  <div v-if="storedData.state === 'loading'">loading</div>
  <div v-else-if="storedData.state === 'empty'">nodata</div>
  <div v-else>
    <svg class="executionsMatrix">
      <template v-for="(w, windex) in storedData.data.weeks">
        <g
          :transform="`translate(${windex * 16}, 0)`"
          class="executionsMatrix__week"
        >
          <rect
            v-for="(d, dindex) in w.days"
            width="11"
            height="11"
            x="0"
            :y="dindex * 15"
            class="executionsMatrix__day"
            :data-date="d.date"
            :data-level="computeDataLevel(d.total)"
            rx="2"
            ry="2"
          >
            {{ computeDataText(d) }}
          </rect>
        </g>
      </template>
    </svg>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";

import { useStore } from "@nanostores/vue";
import dayjs from "dayjs";

import { executionsForMatrix, loadExecutionsMatrix } from "@/stores/series";
import type { SeriesExecutionsForMatrixDay } from "@/types/series";

// import * as ChartImport from "chart.js";
// import { MatrixController, MatrixElement } from "chartjs-chart-matrix";
// import { generateChart } from "vue-chartjs";
// import "chartjs-adapter-dayjs-3";
// const {
//   Chart,
//   Title,
//   Tooltip,
//   Legend,
//   LinearScale,
//   TimeScale,
//   PointElement,
//   LineElement,
// } = ChartImport;

// Chart.register(
//   Title,
//   Tooltip,
//   Legend,
//   LinearScale,
//   TimeScale,
//   PointElement,
//   LineElement,
//   MatrixController,
//   MatrixElement
// );

// const Matrix = generateChart("MatrixChart", "matrix", MatrixController);

const isLoading = ref<boolean>(true);
const storedData = useStore(executionsForMatrix);

function computeDataLevel(n: number): number {
  return Math.ceil((n * 5) / storedData.value.data.max);
}

function computeDataText(d: SeriesExecutionsForMatrixDay): string {
  if (d.total === 0) {
    return `No executions on ${dayjs(d.date).format("MMMM D, YYYY")}`;
  } else if (d.total === 1) {
    return `1 execution on ${dayjs(d.date).format("MMMM D, YYYY")}`;
  } else {
    return `${d.total} executions on ${dayjs(d.date).format("MMMM D, YYYY")}`;
  }
}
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
  await loadExecutionsMatrix();
  isLoading.value = false;
});
</script>

<style lang="scss">
.executionsMatrix {
  padding: var(--space-small);
  width: 100%;

  background-color: white;

  &__day,
  &__day[data-level="0"] {
    fill: var(--grey-200);
    shape-rendering: geometricPrecision;
    background-color: var(--grey-200);
    border-radius: 0.2rem;
    outline: 0.1rem solid var(--grey-300);
    outline-offset: -1px;
  }

  &__day[data-level="1"] {
    fill: var(--green-100);
    background-color: var(--green-100);
    outline: 0.1rem solid var(--green-200);
  }

  &__day[data-level="2"] {
    fill: var(--green-300);
    background-color: var(--green-300);
    outline: 0.1rem solid var(--green-400);
  }

  &__day[data-level="3"] {
    fill: var(--green-500);
    background-color: var(--green-500);
    outline: 0.1rem solid var(--green-600);
  }

  &__day[data-level="4"] {
    fill: var(--green-700);
    background-color: var(--green-700);
    outline: 0.1rem solid var(--green-800);
  }

  &__day[data-level="5"] {
    fill: var(--green-800);
    background-color: var(--green-800);
    outline: 0.1rem solid var(--green-900);
  }
}
</style>
