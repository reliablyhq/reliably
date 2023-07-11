<template>
  <div v-if="true"></div>
  <template v-else>
    <section class="dashboardItem">
      <h2>
        Experiments Contributions
        <span
          class="hasTooltip hasTooltip--bottom-right"
          aria-label="The contributions declared by your experiments"
        >
          <Icon name="help-circle" />
        </span>
      </h2>
      <ExperimentsContributionsRadar client:load />
    </section>
    <section class="dashboardItem">
      <h2>
        Executions Contributions
        <span
          class="hasTooltip hasTooltip--bottom-right"
          aria-label="Aggregates the contributions 
declared by your experiments 
each time they are actually run"
        >
          <Icon name="help-circle" />
        </span>
      </h2>
      <ExecutionsContributionsRadar client:load />
    </section>
  </template>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";

import { useStore } from "@nanostores/vue";
import { contributionsForRadar, loadContributionsData } from "@/stores/series";

import ExperimentsContributionsRadar from "@/components/charts/ExperimentsContributionsRadar.vue";
import ExecutionsContributionsRadar from "@/components/charts/ExecutionsContributionsRadar.vue";

const hasData = ref<boolean>(false);
const storedData = useStore(contributionsForRadar);

const chartData = ref<RadarChartData>({
  labels: [],
  datasets: [
    {
      label: "Contributions",
      backgroundColor: "hsla(329,97%,55%,0.2)",
      borderColor: "hsl(329,97%,55%)",
      pointBackgroundColor: "hsl(329,97%,55%)",
      pointBorderColor: "white",
      pointHoverBackgroundColor: "white",
      pointHoverBorderColor: "hsl(329,97%,55%)",
      data: [],
    },
  ],
});

async function getData(): Promise<void> {
  await loadContributionsData();
  if (storedData.value.datasets.length === 0) {
    hasData.value = false;
  } else {
    hasData.value = true;
    chartData.value.labels = [...storedData.value.labels];
    chartData.value.datasets[0].data = [...storedData.value.datasets[0].data];
  }
}
</script>
