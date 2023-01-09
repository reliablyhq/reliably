<template>
  <LoadingPlaceholder v-if="isLoading" />
  <ul v-else-if="envs.total > 0" class="environmentsList tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell">Name</div>
      <div class="tableList__cell">Vars</div>
      <div class="tableList__cell">Secrets</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <EnvironmentPreview
      v-for="e in envs.environments"
      :environment="(e as Environment)"
      :page="page"
      :key="e.id"
      class="tableList__row"
    />
  </ul>
  <Pager v-if="envs.total > 10" :page="pagerData" />
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import type { Environment } from "@/types/environments";
import type { PagerData } from "@/types/pager";

import { environments, fetchEnvironments } from "@/stores/environments";
import { useStore } from "@nanostores/vue";

import EnvironmentPreview from "@/components/environments/EnvironmentPreview.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import Pager from "@/components/_ui/Pager.vue";

const isLoading = ref(true);
const page = ref<number | undefined>(undefined);
const pagerData = ref<PagerData>({
  currentPage: 1,
  lastPage: 1,
  urlBase: "",
});
const envs = useStore(environments);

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
    lastPage: Math.ceil(envs.value.total / 10),
    urlBase: "/environments/?page=",
  };
  pagerData.value = pager;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentPage();
  await fetchEnvironments(page.value!);
  getpagerData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped></style>
