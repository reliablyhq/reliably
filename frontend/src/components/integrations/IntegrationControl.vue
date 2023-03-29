<template>
  <JsonViewer :json="JSON.stringify(control, null, 2)" :no-padding="true" />
</template>

<script setup lang="ts">
import { toRefs, onMounted } from "vue";
import {
  fetchIntegrationControl,
  integrationControl,
} from "@/stores/integrations";

import { useStore } from "@nanostores/vue";

import JsonViewer from "@/components/_ui/JsonViewer.vue";

const props = defineProps<{
  id: string;
}>();
const { id } = toRefs(props);

const control = useStore(integrationControl);

onMounted(async () => {
  await fetchIntegrationControl(id.value);
});
</script>
