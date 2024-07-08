<template>
  <ul class="tableList">
    <li class="tableList__row tableList__row--header">
      <div class="tableList__cell">Name</div>
      <div class="tableList__cell">Variable</div>
      <div class="tableList__cell">Value</div>
    </li>
    <li class="tableList__row">
      <div class="tableList__cell">Project</div>
      <div class="tableList__cell jsonString jsonString--envvar">
        {{ project.var_name }}
      </div>
      <div class="tableList__cell">{{ project.value }}</div>
    </li>
    <li class="tableList__row">
      <div class="tableList__cell">Region</div>
      <div class="tableList__cell jsonString jsonString--envvar">
        {{ region.var_name }}
      </div>
      <div class="tableList__cell">{{ region.value }}</div>
    </li>
    <li class="tableList__row">
      <div class="tableList__cell">Service Account</div>
      <div class="tableList__cell jsonString jsonString--envvar">
        {{ credentials.var_name }}
      </div>
      <div class="tableList__cell">{{ credentials.value }}</div>
    </li>
  </ul>
</template>

<script setup lang="ts">
import { toRefs, computed } from "vue";

import type { Environment, Secret, Var } from "@/types/environments";

const props = defineProps<{
  settings: Environment;
}>();

const { settings } = toRefs(props);

const project = computed<Var | undefined>(() => {
  return settings.value.envvars.find((v) => v.var_name === "LUEUR_GOOGLE_PROJECT");
});

const region = computed<Var | undefined>(() => {
  return settings.value.envvars.find((v) => v.var_name === "LUEUR_GOOGLE_REGION");
});

const credentials = computed<Secret | undefined>(() => {
  return settings.value.secrets.find((s) => s.key === "gcp-creds");
});
</script>
