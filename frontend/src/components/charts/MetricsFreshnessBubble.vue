<template>
  <div class="metricsScore">
    <div class="metricsScore__controls">
      <button
        @click.prevent="display('experiment')"
        class="pill"
        :class="{ 'pill--active': displayedChart === 'experiment' }"
      >
        Per experiment
      </button>
      <button
        @click.prevent="display('plan')"
        class="pill"
        :class="{ 'pill--active': displayedChart === 'plan' }"
      >
        Per plan
      </button>
    </div>
    <LoadingPlaceholder v-if="isMounting || isComputing" />
    <p v-else-if="!hasData">We don't have this data yet.</p>
    <div v-else class="metricsScore__wrapper">
      <Bubble
        v-if="displayedChart === 'experiment'"
        :chart-data="experimentData"
        :chart-options="chartOptions"
      />
      <Bubble
        v-if="displayedChart === 'plan'"
        :chart-data="experimentData"
        :chart-options="chartOptions"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, computed } from "vue";
import { useStore } from "@nanostores/vue";
import { Bubble } from "vue-chartjs";
import * as ChartImport from "chart.js";

import { metrics, loadMetrics } from "@/stores/series";
import type {
  ChartTooltipContext,
  BubbleChartData,
  ChartCoordinates,
} from "@/types/ui-types";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";

const { Chart, Tooltip, Legend, PointElement, LinearScale } = ChartImport;

Chart.register(Tooltip, Tooltip, Legend, PointElement, LinearScale);

const isMounting = ref<boolean>(true);
const isComputing = ref<boolean>(false);
const hasExperimentData = ref<boolean>(false);
const hasPlanData = ref<boolean>(false);
const hasData = computed<boolean>(() => {
  return hasExperimentData.value || hasPlanData.value;
});
const storedData = useStore(metrics);

const experimentData = ref<BubbleChartData>({
  labels: [],
  datasets: [
    {
      label: "A",
      data: [],
      backgroundColor: "hsl(0, 58%, 65%)",
    },
    {
      label: "B",
      data: [],
      backgroundColor: "hsl(234.55, 22.45%, 90.39%)",
    },
    {
      label: "C",
      data: [],
      backgroundColor: "hsl(103, 44%, 65%)",
    },
    {
      label: "D",
      data: [],
      backgroundColor: "hsl(103, 44%, 65%)",
    },
  ],
});
const experimentTitles = ref<Array<string[]>>([[], [], [], []]);

const planData = ref<BubbleChartData>({
  labels: [],
  datasets: [
    {
      label: "A",
      data: [],
      backgroundColor: "hsl(0, 58%, 65%)",
    },
    {
      label: "B",
      data: [],
      backgroundColor: "hsl(234.55, 22.45%, 90.39%)",
    },
    {
      label: "C",
      data: [],
      backgroundColor: "hsl(103, 44%, 65%)",
    },
    {
      label: "D",
      data: [],
      backgroundColor: "hsl(103, 44%, 65%)",
    },
  ],
});
const planTitles = ref<Array<string[]>>([[], [], [], []]);

async function getData(): Promise<void> {
  await loadMetrics();
}

function computeData() {
  isComputing.value = true;

  if (storedData.value.distributions.scores.per_experiment.length > 0) {
    hasExperimentData.value = true;
  }
  if (storedData.value.distributions.scores.per_plan.length > 0) {
    hasPlanData.value = true;
  }
  if (hasData.value) {
    const eData = storedData.value.distributions.scores.per_experiment;
    const pData = storedData.value.distributions.scores.per_plan;

    if (hasExperimentData.value) {
      eData.forEach((experiment) => {
        if (experiment.score >= 0.9) {
          experimentData.value.datasets[0].data.push({
            x: experiment.freshness,
            y: experiment.score,
            r: experiment.execution_count,
          });
          experimentTitles.value[0].push(experiment.experiment_title);
        } else if (experiment.score >= 0.7) {
          experimentData.value.datasets[1].data.push({
            x: experiment.freshness,
            y: experiment.score,
            r: experiment.execution_count,
          });
          experimentTitles.value[1].push(experiment.experiment_title);
        } else if (experiment.score >= 0.5) {
          experimentData.value.datasets[2].data.push({
            x: experiment.freshness,
            y: experiment.score,
            r: experiment.execution_count,
          });
          experimentTitles.value[2].push(experiment.experiment_title);
        } else {
          experimentData.value.datasets[3].data.push({
            x: experiment.freshness,
            y: experiment.score,
            r: experiment.execution_count,
          });
          experimentTitles.value[3].push(experiment.experiment_title);
        }
      });
    }

    if (hasPlanData.value) {
      pData.forEach((plan) => {
        const p: string = plan.plan_title ? plan.plan_title : plan.plan_id;
        if (plan.score >= 0.9) {
          planData.value.datasets[0].data.push({
            x: plan.freshness,
            y: plan.score,
            r: plan.execution_count,
          });
          planTitles.value[0].push(p);
        } else if (plan.score >= 0.7) {
          planData.value.datasets[1].data.push({
            x: plan.freshness,
            y: plan.score,
            r: plan.execution_count,
          });
          planTitles.value[1].push(p);
        } else if (plan.score >= 0.5) {
          planData.value.datasets[2].data.push({
            x: plan.freshness,
            y: plan.score,
            r: plan.execution_count,
          });
          planTitles.value[2].push(p);
        } else {
          planData.value.datasets[3].data.push({
            x: plan.freshness,
            y: plan.score,
            r: plan.execution_count,
          });
          planTitles.value[3].push(p);
        }
      });
    }
  }

  isComputing.value = false;
}

watch(storedData, () => computeData());

const displayedChart = ref<string>("experiment");
function display(data: string) {
  displayedChart.value = data;
}

const chartOptions = ref({
  responsive: true,
  maintainAspectRatio: false,
  pointRadius: 6,
  scales: {
    x: {
      title: {
        display: true,
        text: "Freshness",
      },
      min: 0,
      max: 100,
      ticks: {
        precision: 0,
      },
      afterDataLimits: (scale: any) => {
        scale.max = 100;
        scale.min = 0;
      },
    },
    y: {
      title: {
        display: true,
        text: "Score",
      },
      scales: {
        ticks: {
          precision: 0,
        },
      },
      afterDataLimits: (scale: any) => {
        scale.max = 1;
        scale.min = 0;
      },
    },
  },
  plugins: {
    legend: {
      display: false,
    },
    tooltip: {
      callbacks: {
        title: function (context: ChartTooltipContext[]) {
          // const title: string[] = [];
          const titles: Array<string[]> =
            displayedChart.value === "experiment"
              ? experimentTitles.value
              : planTitles.value;
          const datasetIndex: number = context[0].datasetIndex;
          const index: number = context[0].dataIndex;
          // console.log("full");
          // console.log(context);
          // context.forEach((ctx) => {
          // title.push(ctx.dataset.label);
          // console.log("each");
          // console.log(ctx.dataset.label);
          // });
          return titles[datasetIndex][index];
        },
        label: function (context: ChartTooltipContext) {
          console.log(context);
          const d: ChartCoordinates = context.dataset.data[
            context.dataIndex
          ] as ChartCoordinates;
          const score: string = scoreNumberToLetter(d.y);
          const freshness: string = `${d.x.toString()}%`;
          // const datasetIndex: number = context.datasetIndex;
          // const index: number = context.dataIndex;
          // const originalData =
          //   displayedChart.value === "experiment"
          //     ? storedData.value.distributions.scores.per_experiment[
          //         context.datasetIndex
          //       ]
          //     : storedData.value.distributions.scores.per_plan[
          //         context.datasetIndex
          //       ];
          // // console.log(originalData);
          return `Score: ${score}. Freshness: ${freshness}.`;
        },
      },
    },
  },
});

function scoreNumberToLetter(score: number): string {
  if (score >= 0.9) {
    return "A";
  } else if (score >= 0.7) {
    return "B";
  } else if (score >= 0.5) {
    return "C";
  } else {
    return "D";
  }
}

onMounted(async () => {
  isMounting.value = true;
  await getData();
  isMounting.value = false;
});
</script>

<style lang="scss" scoped>
.metricsScore {
  margin-top: var(--space-small);

  &__wrapper {
    height: 27rem;

    > div {
      max-height: 100%;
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
