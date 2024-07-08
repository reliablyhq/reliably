<template>
  <form class="snapshotForm form">
    <fieldset>
      <legend>Target</legend>
      <div class="inputWrapper">
        <FilterableSelect
          v-if="ints.length"
          :options="ints"
          v-model="integrationId"
          label="Target"
          :is-required="true"
          default-message="Select a target"
        />
        <p v-else>
          You don't seem to have declared a target yet. A target is
          required to generates snapshots.
          <a href="/integrations/new/">Add your first target</a>.
        </p>
      </div>
      <div class="inputWrapper">
        <button
          @click.prevent="proceed"
          :disabled="isSubmitDisabled"
          class="button button--primary"
        >
          Generate snapshot
        </button>
      </div>
    </fieldset>
  </form>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { useStore } from "@nanostores/vue";
import type {
  NewSnapshot,
} from "@/types/snapshots";
import { createSnapshot } from "@/stores/snapshots";
import type { IntegrationForPlanForm } from "@/types/integrations";
import { integrations, fetchIntegrations } from "@/stores/integrations";
import FilterableSelect from "@/components/_ui/FilterableSelect.vue";

const integrationId = ref<string>("");

const isSubmitDisabled = computed<boolean>(() => {
    return true;
});

const ints = ref<IntegrationForPlanForm[]>([]);
const totalInts = ref<number>(0);
const intsPage = ref<number>(1);
const getIntegrations = async () => {
  await fetchIntegrations(intsPage.value);
  let latestInts = useStore(integrations);
  totalInts.value = latestInts.value.total;
  latestInts.value.integrations.forEach((i) => {
    if (i.provider == "snapshot") {
      ints.value.push({
        name: i.name,
        provider: i.provider,
        id: i.id!,
        vendor: i.vendor!,
      });
    }
  });
  intsPage.value++;
};

const proceed = async () => {
  let snapshot: NewSnapshot = {
    integration_id: integrationId.value,
  };
  await createSnapshot(snapshot);
};

onMounted(async () => {
  await getIntegrations();
});
</script>

<style lang="scss" scoped>
.snapshotForm {
  position: relative;

  display: flex;
  flex-direction: column;
  gap: var(--space-medium);
  margin-right: auto;
  margin-left: auto;
  padding: var(--space-medium);
  width: 50rem;
  max-width: 100%;

  background-color: var(--section-background);
  border-radius: var(--border-radius-m);

  color: var(--text-color-bright);
}
</style>
