<template>
  <time :datetime="timestamp" :title="humanReadable">
    {{ timeAgo }}
  </time>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";
import dayjs from "dayjs";
import relativeTime from "dayjs/plugin/relativeTime";

const props = defineProps<{
  timestamp: string;
}>();
const { timestamp } = toRefs(props);

const timeAgo = computed<string>(() => {
  dayjs.extend(relativeTime);
  return dayjs(timestamp.value).fromNow();
});

const humanReadable = computed<string>(() => {
  return dayjs(timestamp.value).format("D MMMM YYYY, H:mm:ss");
});
</script>
