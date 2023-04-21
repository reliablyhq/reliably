<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <NoData message="No experiments found" v-else-if="exps.total === 0"></NoData>
  <ul v-else class="experimentsList tableList">
    <li class="tableList__row tableList__row--header">
      <div
        class="tableList__cell tableList__cell--center tableList__cell--status"
      ></div>
      <div class="tableList__cell"></div>
      <div class="tableList__cell">Name</div>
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

import NoData from "@/components/_ui/NoData.vue";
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

const getpagerData = () => {
  let pager: PagerData = {
    currentPage: page.value!,
    lastPage: Math.ceil(exps.value.total / 10),
    urlBase: "/experiments/?page=",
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
