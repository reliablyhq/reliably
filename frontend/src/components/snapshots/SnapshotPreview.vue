<template>
  <li class="snapshotPreview tableList__row">
    <div class="snapshotPreview__meta tableList__cell">
      <div class="snapshotPreview__name">
        <a :href="`/snapshots/view/?id=${snapshot.id}`">
          {{ snapshot.title }}
        </a>
      </div>
      <div class="snapshotPreview__info">
        #{{ snapshot.id }} created
        <TimeAgo :timestamp="snapshot.created_date" />
        <span v-if="snapshot.created_by">by {{ snapshot.created_by }}</span>
      </div>
    </div>
    <div class="snapshotPreview__last tableList__cell">
      <TimeAgo v-if="snapshot" :timestamp="snapshot.created_date" />
    </div>
    <div
      class="snapshotPreview__actions tableList__cell tableList__cell--small"
    >
      <DeleteButton @click.prevent="displayDelete" />
    </div>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Snapshot Experiment</template>
      <template #content>
        <ConfirmDeleteExperiment
          :id="snapshot.id"
          :in-place="true"
          :page="page"
          @close="closeDelete"
        />
      </template>
    </ModalWindow>
  </li>
</template>

<script setup lang="ts">
import { toRefs, ref, computed } from "vue";
import type { SnapshotSummary } from "@/types/snapshots";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDeleteSnapshot from "@/components/snapshots/ConfirmDeleteSnapshot.vue";
import DeleteButton from "@/components/_ui/DeleteButton.vue";

const props = defineProps<{
  snapshot: SnapshotSummary;
  page: number;
}>();
const { snapshot, page } = toRefs(props);

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};
</script>

<style lang="scss" scoped>
.snapshotPreview {
  &__score {
    width: 4.6rem;
  }

  &__name {
    a {
      font-size: 1.8rem;
      font-weight: 700;

      text-decoration: none;

      &:hover {
        color: var(--accentColorSecondary);
      }
    }
  }

  &__info {
    color: var(--text-color-dim);
    font-size: 1.2rem;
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
