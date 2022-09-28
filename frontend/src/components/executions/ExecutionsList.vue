<template>
  <LoadingPlaceholder v-if="isLoading" />
  <ul v-else class="executionsList tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell tableList__cell">Status</div>
      <div class="tableList__cell"></div>
      <div class="tableList__cell">Run</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <ExecutionPreview
      v-for="exe in execs"
      :execution="exe"
      :key="exe.id"
      class="tableList__row"
    />
  </ul>
  <Pager v-if="total && total > 10" :page="pagerData" />
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import type { Execution } from "@/types/executions";
import type { PagerData } from "@/types/pager";

import { executions, fetchExecutions } from "@/stores/executions";

import ExecutionPreview from "@/components/executions/ExecutionPreview.vue";
import Pager from "@/components/_ui/Pager.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";

const page = ref<number | undefined>(undefined);
const pagerData = ref<PagerData>({
  currentPage: 1,
  lastPage: 1,
  urlBase: "",
});
const total = ref<number | undefined>(undefined);
const execs = ref<Execution[]>([]);
const isLoading = ref(true);

const getCurrentPage = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("page")) {
    page.value = parseInt(params.get("page")!);
  } else {
    page.value = 1;
  }
};

const getExecutions = async () => {
  await fetchExecutions(page.value!);
  let storeData = executions.get();
  execs.value = storeData.executions;
  total.value = storeData.total;
};

const getpagerData = () => {
  let pager: PagerData = {
    currentPage: page.value!,
    lastPage: Math.ceil(total.value! / 10),
    urlBase: "/executions?page=",
  };
  pagerData.value = pager;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentPage();
  await getExecutions();
  getpagerData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped></style>
