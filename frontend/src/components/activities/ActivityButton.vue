<template>
  <button
    class="activityButton"
    :data-target="moduleArray[0]"
    :data-category="moduleArray[1]"
    :data-type="moduleArray[2]"
    @click.prevent="handleClick"
  >
    <div class="activityButton__target">
      <ActivityLogo :target="activity.target" />
    </div>
    <div class="activityButton__content">
      <div class="activityButton__meta">
        <span :class="classType">
          {{ activity.type }}
        </span>
        <span class="activityButton__type">{{ activity.category }}</span>
      </div>
      <h2 class="activityButton__title">
        <code v-html="breakableName"></code>
      </h2>
      <div class="activityButton__description">{{ activity.description }}</div>
    </div>
  </button>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import type { Activity } from "@/types/ui-types";
import ActivityLogo from "@/components/activities/ActivityLogo.vue";

const props = defineProps<{
  activity: Activity;
}>();
const { activity } = toRefs(props);

const breakableName = computed<string>(() => {
  return activity.value.name.replaceAll("_", "_<wbr>");
});

const classType = computed<string>(() => {
  return `activityButton__type activityButton__type--${activity.value.type}`;
});

const moduleArray = computed<string[]>(() => {
  return activity.value.module.split(".");
});

const emit = defineEmits<{
  (e: "selectActivity", id: string): void;
}>();

function handleClick() {
  emit("selectActivity", activity.value.id);
}
</script>

<style lang="scss">
@use "../../styles/abstracts/mixins" as *;

.activityButton {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  height: 100%;
  width: 100%;
  padding: var(--space-small);

  background-color: var(--grey-100);
  border: none;
  border-radius: var(--border-radius-m);
  cursor: pointer;

  text-align: left;

  transition: all 0.3s ease-in-out;

  &:hover {
    box-shadow: 0 0.1rem 0.3rem rgba(0, 0, 0, 0.025),
      0 0.2rem 0.4rem rgba(0, 0, 0, 0.05), 0 0.8rem 0.8rem rgba(0, 0, 0, 0.08),
      0 0.8rem 2.4rem rgba(0, 0, 0, 0.1);

    transform: translateY(-0.1rem);
    transition: all 0.1s ease-in-out;
  }

  &__target {
    display: flex;
    flex-direction: column;
    gap: var(--space-small);
    padding-right: var(--space-small);
  }

  &__meta {
    display: flex;
    gap: 0.6rem;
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
