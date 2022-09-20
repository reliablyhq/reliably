<template>
  <span
    v-if="isStatusKnown"
    class="experimentStatus"
    :class="statusClass"
    :title="status"
  >
    <span class="screen-reader-text">{{ status }}</span>
  </span>
  <span
    v-else
    class="experimentStatus"
    :class="statusClass"
    title="No status available"
  >
    <span class="screen-reader-text">Unknown</span>
  </span>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";

const props = defineProps<{
  status: string;
  timestamp: string | null;
}>();
const { status, timestamp } = toRefs(props);

const statuses = ["deviated", "completed", "interrupted", "aborted"];
const isStatusKnown = computed<boolean>(() => {
  return statuses.includes(status.value);
});

const statusClass = computed<string>(() => {
  if (status.value === "deviated") {
    return "experimentStatus--deviated";
  } else if (status.value === "completed") {
    return "experimentStatus--completed";
  } else if (["aborted", "interrupted"].includes(status.value)) {
    return "experimentStatus--interrupted";
  } else {
    return "experimentStatus--unknown";
  }
});
</script>

<style lang="scss" scoped>
.experimentStatus {
  display: inline-block;
  height: 1.2rem;
  width: 1.2rem;

  border-radius: 50%;

  color: white;
  font-size: 1.4rem;
  font-weight: 500;
  text-align: center;
  text-transform: capitalize;

  &--deviated {
    background-color: var(--statusColor-ko);
  }

  &--interrupted {
    background-color: var(--statusColor-warning);
  }

  &--completed {
    background-color: var(--statusColor-ok);
  }

  &--unknown {
    background-color: var(--statusColor-unknown);
  }
}
</style>
