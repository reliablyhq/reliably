<template>
  <li class="timelineEvent" :class="{ 'timelineEvent--odd': isOdd }">
    <ExecutionTimelineEventIcon :event="event" :isOdd="isOdd" />
    <div class="timelineEvent__content">
      <time
        class="timelineEvent__time"
        :class="{ 'timelineEvent__time--odd': isOdd }"
        :datetime="event.date"
        :title="fullTime"
        >{{ preciseTime }}</time
      >
      <h3 class="timelineEvent__title">{{ event.title }}</h3>
      <div v-if="event.subtitle" class="timelineEvent__subtitle">
        {{ event.subtitle }}
      </div>
      <div class="timelineEvent__pills pills">
        <template v-if="event.steady_state_met !== undefined">
          <div
            class="timelineEvent__pill timelineEvent__pill--ok pill"
            v-if="event.steady_state_met"
          >
            Steady State Met
          </div>
          <div
            class="timelineEvent__pill timelineEvent__pill--ko pill"
            v-if="!event.steady_state_met"
          >
            Steady State Not Met
          </div>
        </template>
        <template v-if="event.tolerance_met !== undefined">
          <div
            class="timelineEvent__pill timelineEvent__pill--ok pill"
            v-if="event.tolerance_met"
          >
            Tolerance Met
          </div>
          <div
            class="timelineEvent__pill timelineEvent__pill--ko pill"
            v-if="!event.tolerance_met"
          >
            Tolerance Not Met
          </div>
        </template>
      </div>
      <div
        v-if="event.execution_status"
        class="timelineEvent__experimentStatus"
      >
        <ExperimentStatus :status="event.execution_status" />
      </div>
    </div>
  </li>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import dayjs from "dayjs";

import ExecutionTimelineEventIcon from "@/components/executions/ExecutionTimelineEventIcon.vue";
import ExperimentStatus from "@/components/experiments/ExperimentStatus.vue";
import type { ExecutionTimelineEvent } from "@/types/executions";

const props = defineProps<{
  event: ExecutionTimelineEvent;
  isOdd?: boolean;
}>();
const { event } = toRefs(props);

const fullTime = computed<string>(() => {
  return dayjs(event.value.date).format("D MMMM YYYY, H:mm:ss");
});

const preciseTime = computed<string>(() => {
  return dayjs(event.value.date).format("H:mm:ss.SSS");
});
</script>

<style lang="scss" scoped>
.timelineEvent {
  position: relative;
  z-index: 2;

  display: flex;
  flex-direction: row-reverse;
  padding-top: var(--space-medium);

  @media (min-width: 44rem) {
    padding-top: 0;
  }

  & + & {
    margin-top: var(--space-large);
  }

  &__content {
    position: relative;

    display: flex;
    flex-direction: column;
    padding: var(--space-small);
    width: calc(100% - 7.2rem);

    background-color: white;
    border-radius: var(--border-radius-m);

    @media (min-width: 44rem) {
      width: calc(50% - 4.8rem);
    }

    &::after {
      content: "";

      position: absolute;
      top: 1.2rem;
      left: -0.8rem;
      z-index: -1;

      display: block;
      height: 0;
      width: 0;

      border-top: 1.2rem solid transparent;
      border-right: 1.2rem solid white;
      border-bottom: 1.2rem solid transparent;
      border-left: 0;
    }
  }

  &__time {
    position: absolute;
    top: -2.4rem;
    left: 0;

    color: var(--text-color-dim);
    font-size: 1.2rem;
    text-align: right;

    @media (min-width: 44rem) {
      top: 2.4rem;
      left: -9.6rem;

      font-size: 1.4rem;

      transform: translate(-100%, -50%);
    }
  }

  &__title {
    margin-top: 0;
    margin-bottom: 0;
    font-size: 1.6rem;
  }

  &__subtitle {
    order: -1;

    color: var(--text-color-dim);
    font-size: 1.2rem;
    text-transform: uppercase;
  }

  &__pills {
    &:not(:empty) {
      margin-top: var(--space-small);
    }
  }

  &__pill {
    color: white;
    font-size: 1.4rem;

    &--ok {
      background-color: var(--statusColor-ok);
    }

    &--ko {
      background-color: var(--statusColor-warning);
    }
  }

  &__experimentStatus {
    margin-top: var(--space-small);
  }

  &--odd {
    @media (min-width: 44rem) {
      flex-direction: row;
    }

    .timelineEvent__time {
      @media (min-width: 44rem) {
        right: auto;
        left: calc(100% + 9.6rem);

        text-align: left;
        transform: translate(0, -50%);
      }
    }

    .timelineEvent__content {
      @media (min-width: 44rem) {
        &::after {
          right: -0.8rem;
          left: auto;

          border-right: 0;
          border-left: 1.2rem solid white;
        }
      }
    }
  }
}
</style>
