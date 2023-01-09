<template>
  <li class="environmentPreview tableList__row">
    <div class="tableList__cell environmentPreview__name">
      <a :href="`/environments/view?id=${environment.id}`">
        <span>{{ environment.name }}</span>
      </a>
      <small>Created <TimeAgo :timestamp="environment.created_date" /></small>
    </div>
    <div class="tableList__cell environmentPreview__vars">
      {{ environmentVars }}
    </div>
    <div class="tableList__cell environmentPreview__secrets">
      {{ environmentSecrets }}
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
      <template #title>Delete Environment</template>
      <template #content>
        <ConfirmDeleteEnvironment
          :id="environment.id!"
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
import type { Environment } from "@/types/environments";
import type { Repository } from "@/types/ui-types";

import TimeAgo from "@/components/_ui/TimeAgo.vue";
import DeleteButton from "@/components/_ui/DeleteButton.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ConfirmDeleteEnvironment from "@/components/environments/ConfirmDeleteEnvironment.vue";

// import { urlToRepository } from "@/utils/strings";

const props = defineProps<{
  environment: Environment;
  page?: number;
}>();
const { environment, page } = toRefs(props);

// const environmentVars = ref<string>("");
// const environmentSecrets = ref<string>("");

// function getVars(): void {
//   let varsStr = "";
//   let secretsStr = "";
//   if (environment.value !== undefined) {
//     environment.value.envvars.forEach((v) => {
//       varsStr += `${v.var_name}, `;
//     });
//     varsStr = varsStr.slice(0, varsStr.length - 1);

//     environment.value.secrets.forEach((s) => {
//       secretsStr += `${s.key}, `;
//     });
//     secretsStr = secretsStr.slice(0, secretsStr.length - 1);
//   }
//   environmentVars.value = varsStr;
//   environmentSecrets.value = secretsStr;
// }

const environmentVars = computed<string>(() => {
  let varsStr = "";
  if (environment !== undefined) {
    environment.value.envvars.forEach((v) => {
      varsStr += `${v.var_name}, `;
    });
    varsStr = varsStr.slice(0, varsStr.length - 2);
  }
  return varsStr;
});

const environmentSecrets = computed<string>(() => {
  let secretsStr = "";
  if (environment !== undefined) {
    environment.value.secrets.forEach((s) => {
      secretsStr += `${s.key}, `;
    });
    secretsStr = secretsStr.slice(0, secretsStr.length - 2);
  }
  return secretsStr;
});

// const repository = computed<Repository | null>(() => {
//   if (deployment.value.definition.type === "github") {
//     return urlToRepository(
//       (deployment.value.definition as GitHubDeploymentDefinition).repo
//     );
//   } else {
//     return null;
//   }
// });

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};
</script>

<style lang="scss" scoped>
.environmentPreview {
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
