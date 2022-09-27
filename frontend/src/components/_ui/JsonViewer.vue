<template>
  <div class="jsonViewer" :class="{ 'jsonViewer--noPadding': noPadding }">
    <div class="jsonViewer__content" v-html="highlightedJson"></div>
    <button
      v-if="isSupported"
      @click="copy(json)"
      class="button button--icon clipboard"
      :class="{ 'clipboard--success': copied }"
    >
      <ClipboardIcon />
    </button>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";
import { getHighlighter, setCDN } from "shiki";
import { useClipboard } from "@vueuse/core";
import ClipboardIcon from "@/components/svg/ClipboardIcon.vue";

const props = defineProps<{
  json: string;
  noPadding?: boolean;
}>();
const { json } = toRefs(props);

const highlightedJson = ref<string>("");

const highlight = async () => {
  const highlighter = await getHighlighter({
    themes: ["min-light"],
    langs: ["json"],
  });

  highlightedJson.value = highlighter.codeToHtml(json.value, { lang: "json" });
};

// const source = ref("Hello");
const { text, copy, copied, isSupported } = useClipboard();

onMounted(async () => {
  setCDN("/shiki/"); // shiki is in the /public directory
  await highlight();
});
</script>

<style lang="scss" scoped>
.jsonViewer {
  position: relative;

  padding: var(--space-small);

  &--noPadding {
    padding: 0;
  }

  &__content {
    overflow-x: auto;
  }

  .clipboard {
    position: absolute;
    top: var(--space-small);
    right: var(--space-small);

    visibility: hidden;

    &--success {
      background-color: var(--statusColor-ok);

      color: white;
    }
  }

  &:hover {
    .clipboard {
      visibility: visible;
    }
  }
}
</style>
