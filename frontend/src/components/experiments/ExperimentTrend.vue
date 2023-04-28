<template>
  <ol v-if="trend !== null" class="experimentTrend list-reset">
    <li v-for="t in fullTrend" :key="t[0]" class="experimentTrend__item">
      <a
        v-if="t[0] !== ''"
        :href="`/executions/view/?id=${t[0]}&exp=${exp}`"
        class="experimentTrend__dot hasTooltip hasTooltip--bottom-center"
        :label="humanReadableTime(t[1])"
        :aria-label="humanReadableTime(t[1])"
        :class="scoreToClass(t[2])"
      >
        <span></span>
        <span class="screen-reader-text">
          Score: {{ t[2] }}, date: {{ humanReadableTime(t[1]) }}. View
          execution.
        </span>
      </a>
      <span v-else class="experimentTrend__dot experimentTrend__dot--empty">
        <span></span>
      </span>
    </li>
  </ol>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";

import { humanReadableTime } from "@/utils/strings";

const props = defineProps<{
  exp: string;
  trend: [string, string, number][] | null;
}>();
const { exp, trend } = toRefs(props);

const fullTrend = ref<[string, string, number][]>([]);
function fillTrend() {
  if (trend.value === null) {
    fullTrend.value = Array.from({ length: 10 }, (_, i) => ["", "", 0]);
  } else {
    fullTrend.value = trend.value;
    const toReach: number = 10 - fullTrend.value.length;
    for (let i: number = 0; i < toReach; i++) {
      fullTrend.value.unshift(["", "", 0]);
    }
  }
}

function scoreToClass(s: number): string {
  if (s === 0) {
    return "experimentTrend__dot--bad";
  } else if (s === 0.5) {
    return "experimentTrend__dot--ok";
  } else if (s === 1) {
    return "experimentTrend__dot--good";
  } else {
    return "";
  }
}

onMounted(() => {
  fillTrend();
});
</script>

<style lang="scss" scoped>
.experimentTrend {
  display: flex;
  align-items: flex-end;
  gap: 0.6rem;

  &__item {
    display: flex;
    align-items: flex-end;
    height: 3.6rem;
    width: 1.2rem;
  }

  &__dot {
    --bg: var(--grey-500);
    --h: 1.2rem;

    > span:first-child {
      display: inline-block;
      height: var(--h);
      width: 1.2rem;

      border-radius: 0.6rem;
      background-color: var(--bg);

      transition: transform 0.2s ease-in-out;
    }

    &--bad {
      --bg: rgb(255, 60, 88);
    }

    &--ok {
      --bg: orange;
      --h: 2.4rem;
    }

    &--good {
      --bg: var(--green-400);
      --h: 3.6rem;
    }

    &--empty {
      --bg: transparent;
      --h: 3.6rem;

      > span {
        border: 0.1rem dashed var(--grey-600);
      }
    }

    &:not(span):hover {
      > span:first-child {
        transform: scaleX(1.2);
      }
    }
  }
}
</style>
