<template>
  <LoadingPlaceholder v-if="isLoading" />
  <ul v-else-if="exps.total > 0" class="experimentsList tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell tableList__cell--center"></div>
      <div class="tableList__cell">Experiment</div>
      <div class="tableList__cell">Last Execution</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <ExperimentPreview
      v-for="experiment in exps.experiments"
      :experiment="(experiment as SimpleExperiment)"
      :page="page!"
      :key="experiment.id"
      class="tableList__row"
    />
  </ul>
  <Pager v-if="exps.total > 10" :page="pagerData" />
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import type { SimpleExperiment } from "@/types/experiments";
import type { PagerData } from "@/types/pager";

import { experiments, fetchExperiments } from "@/stores/experiments";
import { useStore } from "@nanostores/vue";

import ExperimentPreview from "@/components/experiments/ExperimentPreview.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import Pager from "@/components/_ui/Pager.vue";

const isLoading = ref(true);
const page = ref<number | undefined>(undefined);
const pagerData = ref<PagerData>({
  currentPage: 1,
  lastPage: 1,
  urlBase: "",
});
// const total = ref<number | undefined>(undefined);
// const exps = ref<SimpleExperiment[]>([]);
const exps = useStore(experiments);

const getCurrentPage = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("page")) {
    page.value = parseInt(params.get("page")!);
  } else {
    page.value = 1;
  }
};

// const getExperiments = async () => {
//   await fetchExperiments(page.value!);
//   let storeData = experiments.get();
//   exps.value = storeData.experiments;
//   total.value = storeData.total;
// };

const getpagerData = () => {
  let pager: PagerData = {
    currentPage: page.value!,
    lastPage: Math.ceil(exps.value.total / 10),
    urlBase: "/experiments?page=",
  };
  pagerData.value = pager;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentPage();
  await fetchExperiments(page.value!);
  getpagerData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped></style>
