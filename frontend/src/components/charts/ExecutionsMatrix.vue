<template>
  <div v-if="storedData.state === 'loading'">loading</div>
  <div v-else-if="storedData.state === 'empty'">nodata</div>
  <div v-else>
    <svg class="executionsMatrix" width="480" height="168">
      <g transform="translate(40, 28)">
        <g
          v-for="(w, windex) in storedData.data.weeks"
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
          <text
            v-if="isNewMonth(w.month)"
            class="executionsMatrix__label"
            x="0"
            y="-8"
          >
            {{ w.month }}
          </text>
        </g>
        <text
          class="executionsMatrix__label"
          text-anchor="start"
          dx="-30"
          dy="9"
          style="display: none"
        >
          Sun
        </text>
        <text
          class="executionsMatrix__label"
          text-anchor="start"
          dx="-30"
          dy="24"
        >
          Mon
        </text>
        <text
          class="executionsMatrix__label"
          text-anchor="start"
          dx="-30"
          dy="39"
          style="display: none"
        >
          Tue
        </text>
        <text
          class="executionsMatrix__label"
          text-anchor="start"
          dx="-30"
          dy="55"
        >
          Wed
        </text>
        <text
          class="executionsMatrix__label"
          text-anchor="start"
          dx="-30"
          dy="70"
          style="display: none"
        >
          Thu
        </text>
        <text
          class="executionsMatrix__label"
          text-anchor="start"
          dx="-30"
          dy="85"
        >
          Fri
        </text>
        <text
          class="executionsMatrix__label"
          text-anchor="start"
          dx="-30"
          dy="99"
          style="display: none"
        >
          Sat
        </text>
      </g>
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

let currentDisplayedMonth: string = "";
function isNewMonth(month: string): boolean {
  if (month === currentDisplayedMonth) {
    return false;
  } else {
    currentDisplayedMonth = month;
    return true;
  }
  // return true;
}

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

  &__label {
    padding: 0.125em 0.5em 0.125em 0;
    font-size: 1.2rem;
    font-weight: 400;
    color: var(--text-color);
    text-align: left;
    fill: var(--text-color);
  }
}
</style>
