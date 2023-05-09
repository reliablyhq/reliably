<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <article
    class="experimentFromTemplate"
    v-else-if="temp !== undefined && temp !== null && temp.id !== undefined"
  >
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          <span>
            Create an experiment from template {{ temp.manifest.metadata.name }}
          </span>
        </h1>
      </div>
    </header>
    <section class="experimentMetadata">
      <h2>Experiment metadata</h2>
      <form class="form">
        <div class="experimentMetadata__title">
          <label class="experimentMetadata__subtitle">Title</label>
          <div v-if="!editTitle">
            <h3>{{ temp.manifest.spec.template.title }}</h3>
            <button
              class="button button--creative button--small"
              @click.prevent="toggleEditTitle"
            >
              Edit
            </button>
          </div>
          <div v-else>
            <div class="inputWrapper">
              <input
                type="text"
                id="experimentTitle"
                v-model="experimentTitle"
              />
              <label for="experimentTitle" class="screen-reader-text">
                Edit experiment title
              </label>
              <button
                class="button button--creative button--small"
                @click.prevent="saveTitle"
              >
                Save
              </button>
              <button
                class="button button--ghost button--small"
                @click.prevent="toggleEditTitle"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
        <div class="experimentMetadata__description">
          <label class="experimentMetadata__subtitle">Description</label>
          <div v-if="!editDescription">
            <p>{{ temp.manifest.spec.template.description }}</p>
            <button
              class="button button--creative button--small"
              @click.prevent="toggleEditDescription"
            >
              Edit
            </button>
          </div>
          <div v-else>
            <div class="inputWrapper">
              <textarea
                id="experimentDescription"
                v-model="experimentDescription"
              />
              <label for="experimentDescription" class="screen-reader-text">
                Edit experiment description
              </label>
              <button
                class="button button--creative button--small"
                @click.prevent="saveDescription"
              >
                Save
              </button>
              <button
                class="button button--ghost button--small"
                @click.prevent="toggleEditDescription"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      </form>
    </section>
    <section class="experimentConfiguration">
      <h2>Configuration</h2>
      <ul class="configurationFields list-reset">
        <li
          v-for="(conf, index) in temp.manifest.spec.schema.configuration"
          class="configurationField"
          :key="index"
        >
          <div>
            <form class="form">
              <div class="inputWrapper">
                <label :for="`preview-${index}`">
                  {{ conf.title }}
                  <span v-if="conf.required" class="required"> Required </span>
                </label>
                <input
                  type="text"
                  :id="`preview-${index}`"
                  :placeholder="conf.placeholder"
                  :required="conf.required"
                  v-model="tempConfig[conf.key]"
                  @blur="updateConfiguration(conf.key)"
                />
                <p v-if="conf.help !== ''" class="inputWrapper__help">
                  {{ conf.help }}
                </p>
              </div>
            </form>
          </div>
        </li>
      </ul>
    </section>
    <section class="experimentSave">
      <button class="button button--primary">Save experiment</button>
    </section>
    <section class="experimentPreview">
      <h2>Preview</h2>
      <div>
        <JsonViewer :json="JSON.stringify(experiment, null, 2)" />
      </div>
    </section>
  </article>
  <NoData v-else message="We couldn't find an experiment with this ID." />
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { shortenUuid } from "@/utils/strings";
import { useStore } from "@nanostores/vue";

import type {
  EnvConfiguration,
  ExperimentDefinition,
  ExperimentImportPayload,
} from "@/types/experiments";

import { template, fetchTemplate } from "@/stores/templates";
import { importExperiment } from "@/stores/experiments";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import TagList from "@/components/_ui/TagList.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";
import JsonViewer from "@/components/_ui/JsonViewer.vue";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const temp = useStore(template);
const experiment = ref<ExperimentDefinition | null>(null);

function getCurrentId() {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("id")) {
    id.value = params.get("id")!;
  }
}

async function getTemplate() {
  await fetchTemplate(id.value!);
}

function getExperimentFromTemplate() {
  if (temp.value) {
    experiment.value = temp.value.manifest.spec
      .template as ExperimentDefinition;
  }
}

const setMetaData = () => {
  let title = "Template · Reliably";
  if (temp.value !== undefined && temp.value !== null) {
    title = `Create experiment from template ${temp.value.manifest.metadata.name} · Reliably`;
  }
  document.title = title;
};

const hasLabels = computed<boolean>(() => {
  if (
    temp.value === undefined ||
    temp.value === null ||
    temp.value.manifest.metadata.labels === undefined
  ) {
    return false;
  }
  return temp.value.manifest.metadata.labels.length > 0;
});

const editTitle = ref<boolean>(false);
const experimentTitle = ref<string>("");
function toggleEditTitle() {
  editTitle.value = !editTitle.value;
}
function getExperimentTitle() {
  if (experiment.value) {
    experimentTitle.value = experiment.value.title;
  }
}
function saveTitle() {
  if (experiment.value !== null) {
    experiment.value.title = experimentTitle.value;
    toggleEditTitle();
  }
}

const editDescription = ref<boolean>(false);
const experimentDescription = ref<string>("");
function toggleEditDescription() {
  editDescription.value = !editDescription.value;
}
function getExperimentDescription() {
  if (experiment.value) {
    experimentDescription.value = experiment.value.description;
  }
}
function saveDescription() {
  if (experiment.value !== null) {
    experiment.value.description = experimentDescription.value;
    toggleEditDescription();
  }
}

const tempConfig = ref<{ [key: string]: string | number | boolean }>({});
function updateConfiguration(key: string) {
  if (experiment.value?.configuration !== undefined) {
    const target = Object.keys(experiment.value?.configuration).find((k) => {
      return (
        (experiment.value?.configuration![k] as EnvConfiguration).key === key
      );
    });
    if (target !== undefined) {
      (experiment.value.configuration[target] as EnvConfiguration).default =
        tempConfig.value[key];
    }
  }
}

async function importFromJson() {
  let exp: string = JSON.stringify(experiment.value);
  let e: ExperimentImportPayload = {
    experiment: exp,
  };
  await importExperiment(e);
}

onMounted(async () => {
  isLoading.value = true;
  getCurrentId();
  await getTemplate();
  setMetaData();
  getExperimentFromTemplate();
  getExperimentTitle();
  getExperimentDescription();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.experimentFromTemplate {
  > section + section {
    margin-top: var(--space-large);
  }

  .experimentMetadata,
  .experimentConfiguration,
  .experimentSave {
    margin-right: auto;
    margin-left: auto;
    max-width: 100%;
    width: 50rem;
  }

  .experimentMetadata {
    .form {
      padding: var(--space-small);

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);

      > div + div {
        margin-top: var(--space-medium);
      }
    }

    &__subtitle {
      color: var(--text-color-dim);
      font-size: 1.4rem;
      text-transform: uppercase;
    }

    &__title {
      > div {
        display: flex;
        align-items: center;
        gap: var(--space-small);

        h3 {
          margin-bottom: 0;
        }

        &:first-child {
          margin-right: auto;
        }

        .inputWrapper {
          display: flex;
          align-items: center;
          gap: var(--space-small);

          button + button {
            margin-left: 0;
          }
        }
      }
    }

    &__description {
      p,
      textarea {
        margin-bottom: var(--space-small);
      }

      p {
        max-width: 50ch;
      }

      textarea {
        height: 8rem;
        width: 52ch;
      }
    }
  }

  .experimentConfiguration {
    margin-right: auto;
    margin-left: auto;
    max-width: 100%;
    width: 50rem;

    .configurationFields {
      padding: var(--space-small);

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);

      li + li {
        margin-top: var(--space-medium);
      }
    }
  }

  .experimentPreview {
    > div {
      margin-top: var(--space-medium);

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);
    }
  }
}
</style>
