<template>
  <LoadingPlaceholder v-if="isLoading" />
  <ul v-else-if="data.total > 0" class="plansList tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell">Plan</div>
      <div class="tableList__cell">Experiments</div>
      <div class="tableList__cell">Environment</div>
      <div class="tableList__cell">Schedule</div>
      <div class="tableList__cell">
        <span class="screen-reader-text">Actions</span>
      </div>
    </li>
    <PlanPreview
      v-for="plan in data.plans"
      :plan="(plan as Plan)"
      :page="page!"
      :key="plan.id"
      class="tableList__row"
    />
  </ul>
  <Pager v-if="data.total > 10" :page="pagerData" />
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import type { Plan } from "@/types/plans";
import type { PagerData } from "@/types/pager";

import { useStore } from "@nanostores/vue";
import { plans, fetchPlans } from "@/stores/plans";

import PlanPreview from "@/components/plans/PlanPreview.vue";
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
// const fetched = ref<Plan[]>([]);
const data = useStore(plans);

const getCurrentPage = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("page")) {
    page.value = parseInt(params.get("page")!);
  } else {
    page.value = 1;
  }
};

// const getPlans = async () => {
//   await fetchPlans(page.value!);
//   let storeData = plans.get();
//   fetched.value = storeData.plans;
//   total.value = storeData.total;
// };

const getpagerData = () => {
  let pager: PagerData = {
    currentPage: page.value!,
    lastPage: Math.ceil(data.value.total / 10),
    urlBase: "/plans?page=",
  };
  pagerData.value = pager;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentPage();
  await fetchPlans(page.value!);
  getpagerData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped></style>
