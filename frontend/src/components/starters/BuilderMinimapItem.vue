<template>
  <div class="minimapActivity">
    <span
      v-if="isNameTooLong"
      class="minimapActivity__name"
      :title="activity.name"
    >
      {{ displayedName }}
    </span>
    <span v-else class="minimapActivity__name">{{ displayedName }}</span>
    <span class="minimapActivity__type" :class="activityTypeClass">
      <span class="screen-reader-text">{{ activity.type }}</span>
    </span>
  </div>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import type { Activity } from "@/types/ui-types";

const props = defineProps<{
  activity: Activity;
}>();
const { activity } = toRefs(props);

const isNameTooLong = computed<boolean>(() => {
  return activity.value.name.length > 25;
});

const displayedName = computed<string>(() => {
  if (isNameTooLong.value) {
    return `${activity.value.name.substring(0, 24)}...`;
  } else {
    return activity.value.name;
  }
});

const activityTypeClass = computed<string>(() => {
  return `minimapActivity__type--${activity.value.type}`;
});
</script>

<style lang="scss" scoped>
.minimapActivity {
  display: flex;
  flex-direction: row-reverse;
  gap: 0.6rem;
  padding: 0.6rem;

  background-color: white;
  border-radius: var(--border-radius-s);

  &__name {
    color: var(--inline-code-color);
    font-family: var(--monospace-font);
    font-size: 1.2rem;
  }
}
</style>
