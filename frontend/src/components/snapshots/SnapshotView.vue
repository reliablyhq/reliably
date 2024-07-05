<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <article class="snapshotView" v-else-if="snapshot !== undefined && snapshot.id">
    <header class="pageHeader"></header>
    <section class="snapshotInfo"></section>
  </article>
  <NoData v-else message="We couldn't find a snapshot with this ID." />
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";
import type {
  Snapshot,
} from "@/types/deployments";
import type { MultiButtonOption } from "@/types/ui-types";

import { snapshot, fetchSnapshot } from "@/stores/snapshots";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import MultiButton from "@/components/_ui/MultiButton.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDeleteSnapshot from "@/components/snapshots/ConfirmDeleteSnapshot.vue";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const deploy = ref<Deployment | undefined>(undefined);

const manageActions = ref<MultiButtonOption[]>([
  {
    label: "Clone",
    action: "clone",
    icon: "copy",
  },
  {
    label: "Edit",
    action: "edit",
    icon: "edit",
  },
  {
    label: "Delete",
    action: "delete",
    icon: "trash",
    warning: true,
  },
]);

const getCurrentId = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("id")) {
    id.value = params.get("id")!;
  }
};

const getSnapshot = async () => {
  await fetchSnapshot(id.value!);
  snapshot.value = snapshot.get() as Snapshot;
};

async function handleMultiButtonAction(action: string) {
  if (action === "delete") {
    displayDelete();
  } else if (action === "edit") {
    displayEdit();
  } else if (action === "clone") {
    displayClone();
  }
}

const isDeleteDisplayed = ref<boolean>(false);
const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};

const isEditionDisplayed = ref<boolean>(false);
function displayEdit() {
  isEditionDisplayed.value = true;
}
function closeEdit() {
  isEditionDisplayed.value = false;
}
async function closeEditAndFetch() {
  await getData();
  isEditionDisplayed.value = false;
}

const isCloneDisplayed = ref<boolean>(false);
function displayClone() {
  isCloneDisplayed.value = true;
}
function closeClone() {
  isCloneDisplayed.value = false;
}

async function getData() {
  isLoading.value = true;
  getCurrentId();
  await getSnapshot();
  //setMetaData();
  isLoading.value = false;
}

onMounted(async () => {
  await getData();
});
</script>

<style lang="scss" scoped>
.snapshottView {
  .snapshottInfo {
    dl {
      display: flex;
      margin: 0;
      padding: var(--space-small);

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);

      > div {
        flex: 1 0 auto;
        padding-right: var(--space-small);
      }

      > div + div {
        padding-left: var(--space-small);

        border-left: 1px solid var(--section-separator-color);
      }

      dt {
        color: var(--text-color-dim);
        font-size: 1.4rem;
        text-transform: uppercase;
      }

      dd {
        svg {
          height: 2.4rem;

          vertical-align: -0.6rem;
        }
      }
    }
  }

  > section + section {
    margin-top: var(--space-large);
  }
}
</style>
