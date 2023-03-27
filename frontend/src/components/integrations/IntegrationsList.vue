<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <NoData
    message="You don't have any active integration yet"
    v-if="ints.total === 0"
  />
  <ul v-else class="environmentsList tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell"></div>
      <div class="tableList__cell">Name</div>
      <div class="tableList__cell">Provider</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <IntegrationPreview
      v-for="i in ints.integrations"
      :integration="(i as Integration)"
      :page="page"
      :key="i.id"
    />
  </ul>
  <Pager v-if="ints.total > 10" :page="pagerData" />
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import type { Integration } from "@/types/integrations";
import type { PagerData } from "@/types/pager";

import { integrations, fetchIntegrations } from "@/stores/integrations";
import { useStore } from "@nanostores/vue";

import NoData from "@/components/_ui/NoData.vue";
import IntegrationPreview from "@/components/integrations/IntegrationPreview.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import Pager from "@/components/_ui/Pager.vue";

const isLoading = ref(true);
const page = ref<number | undefined>(undefined);
const pagerData = ref<PagerData>({
  currentPage: 1,
  lastPage: 1,
  urlBase: "",
});
const ints = useStore(integrations);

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
    lastPage: Math.ceil(ints.value.total / 10),
    urlBase: "/integrations/?page=",
  };
  pagerData.value = pager;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentPage();
  await fetchIntegrations(page.value!);
  getpagerData();
  isLoading.value = false;
});
</script>
