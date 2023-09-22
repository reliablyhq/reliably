<template>
  <div class="relatedActivities">
    <p>
      Experiments using <strong>{{ origin }}</strong> often use the following
      related activities. Do you want to add them to your experiment?
    </p>
    <ul class="list-reset">
      <li v-for="id in templateIds" :key="id">
        <ActivityHeader :activity="getTemplateMeta(related[id])" />
      </li>
    </ul>
    <div class="relatedActivities__actions">
      <button class="button button--destructiveLight" @click.prevent="discard">
        Discard
      </button>
      <button class="button button--primary" @click.prevent="add">
        Add activities
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";

import type {
  Template,
  RelatedTemplates,
  RelatedActivity,
} from "@/types/templates";
import type { Activity } from "@/types/ui-types";

import ActivityHeader from "@/components/starters/ActivityHeader.vue";
import type { relatedTemplates } from "@/stores/templates";

const props = defineProps<{
  origin: string;
  related: RelatedTemplates;
}>();
const { origin, related } = toRefs(props);

const emit = defineEmits<{
  (e: "addActivities"): void;
  (e: "discard"): void;
}>();

const templateIds = ref<string[]>([]);

function getTemplateMeta(t: Template): Activity {
  const metadata = t.manifest.metadata;
  const template = t.manifest.spec.template;

  const id = metadata.name;
  const name = metadata.name;
  const target = metadata.labels[0];
  const category = metadata.labels[metadata.labels.length - 1];
  let type = "";
  const description = template.title;
  let module = "";

  if (template.method && template.method.length) {
    type = template.method[0].type;
  } else if (
    template["steady-state-hypothesis"] &&
    template["steady-state-hypothesis"].probes &&
    template["steady-state-hypothesis"].probes.length
  ) {
    type = template["steady-state-hypothesis"].probes[0].type;
  } else if (template.rollbacks && template.rollbacks.length) {
    type = template.rollbacks[0].type;
  }
  module = type;

  return {
    id: id,
    name: name,
    target: target,
    category: category,
    type: type,
    description: description,
    module: module,
  };
}

function add() {
  emit("addActivities");
}

function discard() {
  emit("discard");
}

onMounted(() => {
  templateIds.value = Object.keys(related.value);
});
</script>

<style lang="scss" scoped>
.relatedActivities {
  min-height: 33rem;
  min-width: 40rem;
  padding: var(--space-small);

  > ul {
    display: flex;
    flex-wrap: wrap;
    gap: var(--space-small);
    margin-top: var(--space-medium);
    max-width: 90rem;

    > li {
      flex: 0 1 auto;
      padding: var(--space-small);
      width: 40rem;

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);
    }
  }

  &__actions {
    display: flex;
    justify-content: flex-end;
    gap: var(--space-small);
    margin-top: var(--space-medium);
  }
}
</style>
