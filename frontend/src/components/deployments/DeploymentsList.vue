<template>
  <LoadingPlaceholder v-if="isLoading" />
  <ul v-else-if="deploys.total > 0" class="experimentsList tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell tableList__cell--center"></div>
      <div class="tableList__cell">Name</div>
      <div class="tableList__cell">Repository</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <DeploymentPreview
      v-for="d in deploys.deployments"
      :deployment="d"
      :page="page"
      :key="d.id"
      class="tableList__row"
    />
  </ul>
  <Pager v-if="deploys.total > 10" :page="pagerData" />
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import type { Deployment } from "@/types/deployments";
import type { PagerData } from "@/types/pager";

import { deployments, fetchDeployments } from "@/stores/deployments";
import { useStore } from "@nanostores/vue";

import DeploymentPreview from "@/components/deployments/DeploymentPreview.vue";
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
// const deploys = ref<Deployment[]>([]);
const deploys = useStore(deployments);

const getCurrentPage = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("page")) {
    page.value = parseInt(params.get("page")!);
  } else {
    page.value = 1;
  }
};

const getDeployments = async () => {
  await fetchDeployments(page.value!);
  // let storeData = deployments.get();
  // deploys.value = storeData.deployments;
  // total.value = storeData.total;
};

const getpagerData = () => {
  let pager: PagerData = {
    currentPage: page.value!,
    lastPage: Math.ceil(deploys.value.total / 10),
    urlBase: "/deployments?page=",
  };
  pagerData.value = pager;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentPage();
  // await getDeployments();
  await fetchDeployments(page.value!);
  getpagerData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped></style>
