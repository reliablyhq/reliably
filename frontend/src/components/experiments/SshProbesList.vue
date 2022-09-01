<template>
  <ul class="sshProbes list-reset pills">
    <li v-for="(probe, index) in probes" :key="index">
      <button
        @click.prevent="displayContent(probe)"
        class="sshProbe pill"
        title="Click to display probe definition"
      >
        {{ probe.name }}
        <span class="sshProbe__tolerance" title="Tolerance">
          {{ probe.tolerance }}
        </span>
      </button>
    </li>
  </ul>
  <ModalWindow
    v-if="displayModal"
    :isLarge="true"
    :hasCloseButton="true"
    @close="closeModal"
  >
    <template #title>{{ modalTitle }}</template>
    <template #content>
      <JsonViewer :json="modalContent" />
    </template>
  </ModalWindow>
</template>

<script setup lang="ts">
import { toRefs, ref } from "vue";
import type { Probe } from "@/types/experiments";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import JsonViewer from "@/components/_ui/JsonViewer.vue";

const props = defineProps<{
  probes: Probe[];
}>();
const { probes } = toRefs(props);

const displayModal = ref<boolean>(false);
const modalContent = ref<string>("");
const modalTitle = ref("");
const displayContent = async (item: Probe) => {
  modalContent.value = await JSON.stringify(item, null, 2);
  modalTitle.value = `${item.name} [${item.type}]`;
  displayModal.value = true;
};
const closeModal = () => {
  modalTitle.value = "";
  modalContent.value = "";
  displayModal.value = false;
};
</script>

<style lang="scss" scoped>
.sshProbes {
  .sshProbe {
    &__tolerance {
      display: inline-block;
      padding: 0.1rem 0.2rem;

      background-color: var(--probe-tolerance-background);
      border-radius: var(--border-radius-s);

      color: var(--probe-tolerance-text);
      font-size: 1.4rem;
    }
  }
}
</style>
