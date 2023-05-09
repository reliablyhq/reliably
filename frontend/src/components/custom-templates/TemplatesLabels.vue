<template>
  <ul class="templatesLabels list-reset pills">
    <li v-for="label in Object.keys(testLabels)" :key="label">
      <TemplatesLabel
        :label="{ label: label, active: testLabels[label] }"
        @update-search-params="updateParams"
      />
    </li>
  </ul>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";
import TemplatesLabel from "@/components/custom-templates/TemplatesLabel.vue";

const props = defineProps<{
  labels: readonly string[];
}>();
const { labels } = toRefs(props);

const loc = ref<Location | null>(null);

const testLabels = ref<{ [key: string]: boolean }>({
  kubernetes: false,
  k8s: false,
  aws: false,
  gcp: false,
  security: false,
  latency: false,
  "something else": false,
  Other: false,
});

const queryTerms = ref<string[]>([]);
const getQueryParams = () => {
  console.log("getQueryParams()");
  if (loc.value !== null) {
    let params = new URLSearchParams(loc.value.search);
    queryTerms.value = params.getAll("q");
    queryTerms.value.forEach((t) => {
      testLabels.value[t] = true;
    });
  }
};

function updateParams(term: string, action: string) {
  if (action === "add") {
    if (!queryTerms.value.includes(term)) {
      queryTerms.value.push(term);
    }
  } else if (action === "remove") {
    let index: number = queryTerms.value.indexOf(term);
    if (index !== -1) {
      queryTerms.value.splice(index, 1);
    }
  }
  let queryTermsString = "";
  if (queryTerms.value.length) {
    queryTermsString += "?";
    queryTerms.value.forEach((t) => {
      queryTermsString += `q=${t}&`;
    });
    queryTermsString = queryTermsString.slice(0, -1);
  }
  history.pushState({}, "", queryTermsString);
}

onMounted(() => {
  loc.value = window.location;
  getQueryParams();
});
</script>

<style lang="scss" scoped>
.templatesLabels {
  margin-bottom: var(--space-medium);
}
</style>
