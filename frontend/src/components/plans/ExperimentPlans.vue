<template>
  <LoadingPlaceholder v-if="isLoading" />
  <div v-else-if="plans.length > 0" class="experimentPlansList">
    <div class="experimentPlansList__heading">
      <h2>Plans</h2>
      <p>This experiment is run by the following plans.</p>
    </div>
    <ul class="plansList tableList">
      <li class="tableList__row tableList__row--header">
        <div class="tableList__cell">Plan</div>
        <div class="tableList__cell">Experiments</div>
        <div class="tableList__cell">Environment</div>
        <div class="tableList__cell">Schedule</div>
        <div class="tableList__cell">
          <span class="screen-reader-text">Actions</span>
        </div>
      </li>
      <template v-for="plan in plans" :key="plan.id">
        <PlanPreview
          v-if="plan.status !== 'deleting'"
          :plan="plan"
          :page="0"
          class="tableList__row"
        />
      </template>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { toRefs, onMounted, ref } from "vue";
import type { Plan } from "@/types/plans";

import { useStore } from "@nanostores/vue";
import {
  plansIds,
  plan,
  fetchExperimentPlans,
  fetchPlan,
} from "@/stores/plans";

import PlanPreview from "@/components/plans/PlanPreview.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import Pager from "@/components/_ui/Pager.vue";

const props = defineProps<{
  experimentId: string;
}>();
const { experimentId } = toRefs(props);

const isLoading = ref(true);
const ids = useStore(plansIds);
const plans = ref<Plan[]>([]);

const getPlans = async () => {
  ids.value.forEach(async (id) => {
    await fetchPlan(id);
    const p = useStore(plan);
    if (p.value !== null) {
      plans.value.push(p.value as any);
    }
  });
};

onMounted(async () => {
  isLoading.value = true;
  await fetchExperimentPlans(experimentId.value);
  await getPlans();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.experimentPlansList__heading {
  h2 {
    margin-bottom: 0;
  }

  p {
    margin-bottom: var(--space-small);
    color: var(--text-color-dim);
  }
}
</style>
