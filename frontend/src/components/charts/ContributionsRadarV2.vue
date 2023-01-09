<template>
  <div class="contributionsRadar">
    <h2>Contributions</h2>
    <p v-if="!hasContributions">
      This experiment doesn't declare contributions.
    </p>
    <div v-else class="contributionsRadar__wrapper">
      <VChart class="chart" :option="option" autoresize />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, provide, toRefs, computed, onMounted } from "vue";
import { contributionToString } from "@/utils/contributions";
// import { use } from "echarts/core";
import * as echarts from "echarts/core";
// import * as echarts from "echarts";
import { CanvasRenderer } from "echarts/renderers";
import { RadarChart } from "echarts/charts";
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
} from "echarts/components";
import VChart, { THEME_KEY } from "vue-echarts";
import type { Contributions } from "@/types/experiments";
import type { EChartRadarData, EChartRadarIndicator } from "@/types/ui-types";

echarts.use([
  CanvasRenderer,
  RadarChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
]);

provide(THEME_KEY, "light");

const option = ref<EChartRadarData>({
  title: {
    text: "Basic Radar Chart",
  },
  legend: {
    data: ["Contributions"],
  },
  radar: {
    indicator: [
      // { name: "Sales", max: 6500 },
    ],
  },
  series: [
    {
      name: "",
      type: "radar",
      data: [
        {
          value: [],
          name: "Contributions",
        },
      ],
    },
  ],
});

const props = defineProps<{
  contributions: Contributions | undefined;
}>();
const { contributions } = toRefs(props);

const isLoading = ref(true);

const hasContributions = computed<boolean>(() => {
  if (contributions.value === undefined) {
    return false;
  } else {
    return Object.keys(contributions.value).length > 0;
  }
});

const getData = () => {
  if (contributions.value !== undefined) {
    const labels = Object.keys(contributions.value);
    let d: number[] = [];
    let l: EChartRadarIndicator[] = [];
    labels.forEach((label) => {
      let contribution = contributions.value![label] as string;

      if (contribution === "none") {
        d.push(0);
        l.push({ name: label, max: 3 });
      } else if (contribution === "low") {
        d.push(1);
        l.push({ name: label, max: 3 });
      } else if (contribution === "medium") {
        d.push(2);
        l.push({ name: label, max: 3 });
      } else if (contribution === "high") {
        d.push(3);
        l.push({ name: label, max: 3 });
      }
    });
    option.value.series[0].data[0].value = d;
    option.value.radar.indicator = l;
  }
};

onMounted(() => {
  isLoading.value = true;
  getData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.contributionsRadar {
  width: 30rem;

  h2 {
    margin-top: 0;
    margin-bottom: 0;
  }

  &__wrapper {
    height: 30rem;
  }
}
</style>
