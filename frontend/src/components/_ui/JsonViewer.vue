<template>
  <div class="jsonViewer" :class="{ 'jsonViewer--noPadding': noPadding }">
    <div class="jsonViewer__switcher radioToggle">
      <div class="radioToggle__inputWrapper">
        <input type="radio" id="json" value="json" v-model="displayedLang" />
        <label for="json">JSON</label>
      </div>
      <div class="radioToggle__inputWrapper">
        <input type="radio" id="yaml" value="yaml" v-model="displayedLang" />
        <label for="yaml">YAML</label>
      </div>
    </div>
    <div
      class="jsonViewer__content"
      :class="{ displayed: displayedLang === 'json' }"
      v-html="highlightedJson"
    ></div>
    <div
      class="jsonViewer__content jsonViewer__content--yaml"
      :class="{ displayed: displayedLang === 'yaml' }"
      v-html="highlightedYaml"
    ></div>
    <div class="jsonViewer__clipboard" v-if="isSupported">
      <button
        v-if="displayedLang === 'json'"
        @click="copy(json)"
        class="button button--icon clipboard"
        :class="{ 'clipboard--success': copied }"
      >
        <ClipboardIcon />
      </button>
      <button
        v-if="displayedLang === 'yaml'"
        @click="copy(rawYaml)"
        class="button button--icon clipboard"
        :class="{ 'clipboard--success': copied }"
      >
        <ClipboardIcon />
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";
import { getHighlighter, setCDN } from "shiki";
import * as yaml from "js-yaml";
import { useClipboard } from "@vueuse/core";
import ClipboardIcon from "@/components/svg/ClipboardIcon.vue";

const props = defineProps<{
  json: string;
  noPadding?: boolean;
}>();
const { json } = toRefs(props);

const rawYaml = ref<string>("");

const displayedLang = ref<string>("json");

const highlightedJson = ref<string>("");
const highlightedYaml = ref<string>("");

const highlightJson = async () => {
  const highlighter = await getHighlighter({
    themes: ["min-light"],
    langs: ["json"],
  });

  highlightedJson.value = highlighter.codeToHtml(json.value, { lang: "json" });
};

const dumpYaml = () => {
  rawYaml.value = yaml.dump(JSON.parse(json.value));
};

const highlightYaml = async () => {
  const highlighter = await getHighlighter({
    themes: ["min-light"],
    langs: ["yaml"],
  });

  highlightedYaml.value = highlighter.codeToHtml(rawYaml.value, {
    lang: "yaml",
  });
};

const { copy, copied, isSupported } = useClipboard();

onMounted(async () => {
  setCDN("/shiki/"); // shiki is in the /public directory
  await highlightJson();
  dumpYaml();
  await highlightYaml();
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
    visibility: hidden;

    &.displayed {
      visibility: visible;
    }

    &--yaml {
      position: absolute;
      top: 4rem;
    }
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

<style lang="scss">
.jsonViewer {
  .shiki {
    margin-bottom: 0;
    overflow-x: auto;
  }
}
</style>
