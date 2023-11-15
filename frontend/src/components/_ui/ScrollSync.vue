<template>
  <div class="scrollSync" ref="scrollWrapper">
    <slot />
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";

import { v4 as uuid } from "uuid";

const props = defineProps<{
  group: string;
}>();
const { group } = toRefs(props);

const emit = defineEmits<{
  (
    e: "scroll-sync",
    emitter: string,
    group: string,
    scrollLeft: number,
    scrollWidth: number,
    clientWidth: number,
    offsetWidth: number
  ): void;
}>();

const scrollWrapper = ref(null);
const id = ref<string>("");

function handleScroll(event: Event) {
  if (event.target) {
    const { scrollLeft, scrollWidth, clientWidth, offsetWidth } =
      event.target as HTMLElement;

    window.requestAnimationFrame(() => {
      emit(
        "scroll-sync",
        id.value,
        group.value,
        scrollLeft,
        scrollWidth,
        clientWidth,
        offsetWidth
      );
    });
  }
}

onMounted(() => {
  id.value = uuid();
  if (scrollWrapper.value) {
    const scrollContainer = (scrollWrapper.value! as HTMLElement)
      .firstElementChild;

    scrollContainer?.addEventListener("scroll", handleScroll);
  }

  // (scrollWrapper.value! as HTMLElement).firstElementChild().addEventListener(
  // "scroll",
  // handleScroll
  // );
});
</script>
