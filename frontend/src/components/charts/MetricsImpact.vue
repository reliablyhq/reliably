<template>
  <div class="metricsImpact">
    <div class="metricsImpact__controls">
      <button
        @click.prevent="display('plan')"
        class="pill"
        :class="{ 'pill--active': displayedChart === 'plan' }"
      >
        Per plan
      </button>
      <button
        @click.prevent="display('tag')"
        class="pill"
        :class="{ 'pill--active': displayedChart === 'tag' }"
      >
        Per tag
      </button>
    </div>
    <LoadingPlaceholder v-if="isMounting || isComputing" />
    <p v-else-if="!hasData">We don't have this data yet.</p>
    <div v-else class="metricsImpact__wrapper">
      <div
        v-if="displayedChart === 'plan'"
        :style="`height: ${planData.labels.length * 6}rem`"
      >
        <Bar :chart-data="planData" :chart-options="chartOptions" />
      </div>
      <div
        v-if="displayedChart === 'tag'"
        :style="`height: ${tagData.labels.length * 6}rem`"
      >
        <Bar :chart-data="planData" :chart-options="chartOptions" />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, computed } from "vue";
import { useStore } from "@nanostores/vue";
import { Bar } from "vue-chartjs";
import * as ChartImport from "chart.js";
import dayjs from "dayjs";

import { metrics, loadMetrics } from "@/stores/series";
import type { ChartTooltipContext, StackBarsChartData } from "@/types/ui-types";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";

const { Chart, Tooltip, Legend, BarElement, CategoryScale, LinearScale } =
  ChartImport;

Chart.register(Tooltip, Legend, BarElement, CategoryScale, LinearScale);

const isMounting = ref<boolean>(true);
const isComputing = ref<boolean>(false);
const hasPlanData = ref<boolean>(false);
const hasTagData = ref<boolean>(false);
const hasData = computed<boolean>(() => {
  return hasPlanData.value || hasTagData.value;
});
const storedData = useStore(metrics);
const planWrapper = ref(null);
const tagWrapper = ref(null);

const planData = ref<StackBarsChartData>({
  labels: [],
  datasets: [
    {
      label: "Deviated",
      data: [],
      backgroundColor: "hsl(0, 58%, 65%)",
    },
    {
      label: "Failed",
      data: [],
      backgroundColor: "hsl(234.55, 22.45%, 90.39%)",
    },
    {
      label: "Completed",
      data: [],
      backgroundColor: "hsl(103, 44%, 65%)",
    },
  ],
});

const tagData = ref<StackBarsChartData>({
  labels: [],
  datasets: [],
});

// const COLORS: string[] = [
//   "#f3a93c",
//   "#ee7d56",
//   "#de6177",
//   "#af588d",
//   "#3b4d7c",
//   "#3b4d7c",
//   "#163e59",
// ];

async function getData(): Promise<void> {
  await loadMetrics();
}

function computeData() {
  isComputing.value = true;

  if (storedData.value.distributions.impacts.per_plan.length > 0) {
    hasPlanData.value = true;
  }
  if (storedData.value.distributions.impacts.per_tag?.length > 0) {
    hasTagData.value = true;
  }
  if (hasData.value) {
    const pData = storedData.value.distributions.impacts.per_plan;
    const tData = storedData.value.distributions.impacts.per_tag;

    if (hasPlanData.value) {
      pData.forEach((plan) => {
        planData.value.labels.push(plan.plan_title);
        planData.value.datasets[0].data.push(plan.deviated);
        planData.value.datasets[1].data.push(plan.failed);
        planData.value.datasets[2].data.push(
          plan.total - (plan.deviated + plan.failed)
        );
      });
    }

    if (hasTagData.value) {
      tData.forEach((tag) => {
        tagData.value.labels.push(tag.tag);
        tagData.value.datasets[0].data.push(tag.deviated);
        tagData.value.datasets[1].data.push(tag.failed);
        tagData.value.datasets[2].data.push(
          tag.total - (tag.deviated + tag.failed)
        );
      });
    }
  }

  isComputing.value = false;
}

watch(storedData, () => computeData());

const displayedChart = ref<string>("plan");
function display(data: string) {
  displayedChart.value = data;
}

const chartOptions = ref({
  responsive: true,
  maintainAspectRatio: false,
  indexAxis: "y",
  maxBarThickness: 12,
  scales: {
    // yAxes: [{ ticks: { mirror: true } }],
    x: {
      stacked: true,
      position: "top",
      // gridLines: {
      //   drawBorder: false,
      // },
      ticks: {
        // mirror: true,
      },
    },
    y: {
      stacked: true,
      // gridLines: {
      //   drawBorder: false,
      // },
      grid: {
        display: false,
      },
      ticks: {
        color: "hsl(240, 3.7%, 15.88%)",
        mirror: true,
        labelOffset: -20,
        // padding: {
        //   top: -20,
        // },
        z: 10,
        callback: function (value: any, index: any, ticks: any): string {
          // const label: string = (this as any).getLabelForValue(value);
          // return dayjs(label).format("dd")[0];
          const label: string = (this as any).getLabelForValue(value);
          if (label.length <= 42) {
            return label;
          } else {
            return `${label.substring(0, 39)}...`;
          }
        },
        // stepSize: 1,
        // autoSkip: false,
        // maxRotation: 90,
        // minRotation: 90,
        // padding: -110,
      },
    },
  },
  plugins: {
    legend: {
      display: false,
    },
    // tooltip: {
    //   callbacks: {
    //     label: function (context: ChartTooltipContext) {
    //       let label: string[] = [];
    //       const words: string[] = context.dataset.label.split(" ");
    //       let line: string = "";
    //       words.forEach((word) => {
    //         if (line.length + word.length < 40) {
    //           line = `${line} ${word}`;
    //         } else {
    //           label.push(line);
    //           line = "";
    //           line = word;
    //         }
    //       });
    //       line = `${line}: ${context.dataset.data[context.dataIndex]}`;
    //       label.push(line);
    //       line = "";
    //       return label;
    //     },
    //   },
    // },
  },
});

onMounted(async () => {
  isMounting.value = true;
  await getData();
  isMounting.value = false;
});
</script>

<style lang="scss" scoped>
.metricsImpact {
  margin-top: var(--space-small);

  &__wrapper {
    height: 27rem;
    overflow-y: scroll;

    > div > div {
      height: 100%;
    }

    :deep(canvas) {
      max-width: 100%;
    }
  }

  &__controls {
    display: flex;
    justify-content: center;
    gap: var(--space-small);
    margin-bottom: var(--space-small);
  }
}
</style>
