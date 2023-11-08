<template>
  <div class="activityHeader">
    <div class="activityHeader__target">
      <ActivityLogo :target="activity.target" />
    </div>
    <div class="activityHeader__content">
      <div class="activityHeader__meta">
        <span :class="classType">
          {{ activity.type }}
        </span>
        <span class="activityHeader__type">{{ activity.category }}</span>
        <span
          v-if="isBackground"
          class="activityHeader__type activityHeader__type--background hasTooltip hasTooltip--top-center"
          aria-label="This activity will run in the background"
          label="This activity will run in the background"
        >
          Background
        </span>
      </div>
      <h2 class="activityHeader__title">
        <code v-html="breakableName"></code>
      </h2>
      <div class="activityHeader__description">{{ activity.description }}</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import type { Activity } from "@/types/ui-types";
import ActivityLogo from "@/components/starters/ActivityLogo.vue";

const props = defineProps<{
  activity: Activity;
  isBackground?: boolean;
}>();
const { activity, isBackground } = toRefs(props);

const breakableName = computed<string>(() => {
  return activity.value.name.replaceAll("_", "_<wbr>");
});

const classType = computed<string>(() => {
  return `activityHeader__type activityHeader__type--${activity.value.type}`;
});
</script>

<style lang="scss" scoped>
.activityHeader {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);

  &__target {
    display: flex;
    flex-direction: column;
    gap: var(--space-small);
    padding-right: var(--space-small);
  }

  &__meta {
    display: flex;
    gap: 0.6rem;
    padding-right: 5.4rem;
  }

  &__type {
    padding: 0.1rem 0.3rem;

    background-color: var(--grey-200);
    border-radius: var(--border-radius-s);

    font-size: 1.2rem;
    font-weight: 700;
    text-transform: uppercase;

    &--action {
      background-color: var(--pink-100);

      color: var(--pink-500);
    }

    &--probe,
    &--tolerance {
      background-color: var(--green-100);

      color: var(--green-500);
    }

    &--background {
      margin-left: auto;
      background-color: var(--blue-100);

      color: var(--blue-500);
    }
  }

  &__content {
    max-width: 30rem;
  }

  &__title {
    margin-top: 0;

    color: var(--text-color-bright);
    font-size: 2rem;
    text-decoration: none;

    code {
      padding: 0;

      background-color: transparent;
      border: none;
    }
  }

  &__description {
    color: var(--text-color-dim);
    font-size: 1.4rem;
  }
}
</style>
