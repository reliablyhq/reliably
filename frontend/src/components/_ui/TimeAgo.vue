<template>
  <time :datetime="timeString" :title="humanReadable">
    {{ timeAgo }}
  </time>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";

const props = defineProps<{
  timestamp: string | Date;
}>();
const { timestamp } = toRefs(props);

const timeString = computed<string>(() => {
  if (typeof timestamp.value === "string") {
    return timestamp.value;
  } else {
    return timestamp.value.toDateString();
  }
});

const timeAgo = computed<string>(() => {
  dayjs.extend(relativeTime);
  return dayjs(timestamp.value).fromNow();
});

const humanReadable = computed<string>(() => {
  return dayjs(timestamp.value).format("D MMMM YYYY, H:mm:ss");
});
</script>
