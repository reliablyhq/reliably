<template>
  <span
    v-if="isStatusKnown"
    class="experimentStatus"
    :class="statusClass"
    :title="`${translatedStatus} on ${humanReadableTime}`"
  >
    {{ translatedStatus }}
  </span>
  <span
    v-else
    class="experimentStatus"
    :class="statusClass"
    title="No status available"
  >
    Unknown
  </span>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";

import dayjs from "dayjs";

const props = defineProps<{
  status: string;
  timestamp: string;
}>();
const { status, timestamp } = toRefs(props);

// This overrides the fact we generate dummy data.
const translatedStatus = computed<string>(() => {
  if (status.value === "Northwest") {
    return "completed";
  } else if (status.value === "Southwest") {
    return "deviated";
  } else if (status.value === "Northeast") {
    return "interrupted";
  } else if (status.value === "Southeast") {
    return "";
  } else {
    return status.value;
  }
});

const statuses = ["deviated", "completed", "interrupted", "aborted"];
const isStatusKnown = computed<boolean>(() => {
  return statuses.includes(translatedStatus.value);
});

const statusClass = computed<string>(() => {
  if (translatedStatus.value === "deviated") {
    return "experimentStatus--deviated";
  } else if (translatedStatus.value === "completed") {
    return "experimentStatus--completed";
  } else if (["aborted", "interrupted"].includes(translatedStatus.value)) {
    return "experimentStatus--interrupted";
  } else {
    return "experimentStatus--unknown";
  }
});

const humanReadableTime = computed<string>(() => {
  return dayjs(timestamp.value).format("D MMMM YYYY, H:mm:ss");
});
</script>

<style lang="scss" scoped>
.experimentStatus {
  display: inline-block;
  padding: 0.6rem 1.2rem;

  border-radius: 2rem;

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
