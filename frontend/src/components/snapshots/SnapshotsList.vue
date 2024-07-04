<template>
  <EntityFilter @search="refreshList" />
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <NoData message="No snapshots found" v-else-if="snapshots.total === 0"></NoData>
  <ul v-else class="snapshotsList tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell"></div>
      <div class="tableList__cell">Name</div>
      <div class="tableList__cell">Freshness</div>
      <div class="tableList__cell">Trend</div>
      <div class="tableList__cell">Last Execution</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <SnapshotPreview
      v-for="snapshot in exps.snapshots"
      :experiment="(snapshot as SimpleSnapshot)"
      :page="page!"
      :key="snapshot.id"
      class="tableList__row"
    />
  </ul>
  <Pager v-if="snapshots.total > 10" :page="pagerData" />
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import type { SimpleExperiment } from "@/types/snapshots";
import type { PagerData } from "@/types/pager";

import { snapshots, fetchSnapshots } from "@/stores/snapshots";
import { useStore } from "@nanostores/vue";

import EntityFilter from "@/components/_ui/EntityFilter.vue";
import NoData from "@/components/_ui/NoData.vue";
import SnapshotPreview from "@/components/snapshot/SnapshotPreview.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import Pager from "@/components/_ui/Pager.vue";

const isLoading = ref(true);
const page = ref<number | undefined>(undefined);
const searchTerm = ref<string>("");
const pagerData = ref<PagerData>({
  currentPage: 1,
  lastPage: 1,
  urlBase: "",
});
const exps = useStore(experiments);

const getParams = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("page")) {
    page.value = parseInt(params.get("page")!);
  } else {
    page.value = 1;
  }
  if (params.has("search")) {
    searchTerm.value = params.get("search")!;
  } else {
    searchTerm.value = "";
  }
};

const getPagerData = () => {
  let urlBase: string = "/snapshots/?page=";
  if (searchTerm.value !== "") {
    urlBase = `/snapshots/?search=${searchTerm.value}&page=`;
  }
  let pager: PagerData = {
    currentPage: page.value!,
    lastPage: Math.ceil(snapshots.value.total / 10),
    urlBase: urlBase,
  };
  pagerData.value = pager;
};

async function refreshList() {
  isLoading.value = true;
  getParams();
  await fetchSnapshots(page.value!, searchTerm.value);
  getPagerData();
  isLoading.value = false;
}

onMounted(async () => {
  await refreshList();
});
</script>

<style lang="scss" scoped></style>
