<template>
  <li class="integrationPreview tableList__row">
    <div class="tableList__cell integrationPreview__name">
      <span>{{ integration.name }}</span>
    </div>
    <div class="tableList__cell tableList__cell--small">
      <DeleteButton @click.prevent="displayDelete" />
    </div>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Delete Integration</template>
      <template #content>
        <ConfirmDeleteIntegration
          :id="integration.id!"
          :page="page"
          :in-place="true"
          @close="closeDelete"
        />
      </template>
    </ModalWindow>
  </li>
</template>

<script setup lang="ts">
import { toRefs, computed, ref } from "vue";
import type { Integration } from "@/types/integrations";
import { hasProp } from "@/utils/objects";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import DeleteButton from "@/components/_ui/DeleteButton.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDeleteIntegration from "@/components/integrations/ConfirmDeleteIntegration.vue";

const props = defineProps<{
  integration: Integration;
  page?: number;
}>();
const { integration, page } = toRefs(props);

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};
</script>

<style lang="scss" scoped>
.integrationPreview {
  > .tableList__cell {
    small {
      display: block;

      color: var(--text-color-dim);
      font-size: 1.4rem;
    }
  }

  &__name {
    span {
      font-size: 1.8rem;
      font-weight: 700;
    }
  }

  .deleteButton {
    visibility: hidden;
  }

  &:hover {
    .deleteButton {
      visibility: visible;
    }
  }
}
</style>
