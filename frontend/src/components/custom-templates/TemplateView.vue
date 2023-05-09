<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <article
    class="templateView"
    v-else-if="temp !== undefined && temp !== null && temp.id !== undefined"
  >
    <header class="pageHeader">
      <div>
        <h1 class="pageHeader__title">
          <span>
            {{ temp.manifest.metadata.name }}
            <small>{{ shortenUuid(temp.id) }}</small>
          </span>
        </h1>
        <p>Created <TimeAgo :timestamp="temp.created_date" /></p>
      </div>
      <div class="pageHeader__actions">
        <button
          class="button button--destructiveLight"
          @click.prevent="displayDelete"
        >
          Delete template
        </button>
        <a
          :href="`/experiments/custom-templates/create/?id=${temp.id}`"
          class="button button--creative"
        >
          Create an experiment from this template
        </a>
      </div>
    </header>
    <section class="templateInfo">
      <dl>
        <div>
          <dt>Labels</dt>
          <dd>
            <div v-if="hasLabels" class="templateView__labels">
              <TagList :tags="(temp.manifest.metadata.labels as string[])" />
            </div>
          </dd>
        </div>
        <div>
          <dt>Experiment</dt>
          <dd>{{ temp.manifest.spec.template.title }}</dd>
        </div>
        <div>
          <dt>Description</dt>
          <dd>{{ temp.manifest.spec.template.description }}</dd>
        </div>
        <div>
          <dt>Usage</dt>
          <dd>
            Use this template to create an experiment by overriding a set
            predefined values.
          </dd>
        </div>
      </dl>
    </section>
    <section class="templateConfiguration">
      <div class="templateConfiguration__header">
        <div>
          <h2>Configuration</h2>
          <p>
            These configuration values can be edited when using the template to
            create an experiment.
          </p>
        </div>
        <div>
          <button
            @click="displayExperimentDefinition"
            class="button button--primary"
          >
            View experiment
          </button>
        </div>
      </div>
      <ul class="templateFields list-reset">
        <li
          v-for="(conf, index) in temp.manifest.spec.schema.configuration"
          class="templateField"
          :key="index"
        >
          <h3>{{ conf.key }}</h3>
          <div>
            <div>
              <div v-if="temp.manifest.spec.template.configuration">
                <JsonViewer
                  :json="
                    JSON.stringify(
                      temp.manifest.spec.template.configuration,
                      null,
                      2
                    )
                  "
                />
              </div>
            </div>
            <div>
              <h4>Preview</h4>
              <p>How the field will appear when using the template.</p>
              <form class="form">
                <div class="inputWrapper">
                  <label :for="`preview-${index}`">
                    {{ temp.manifest.spec.schema.configuration[index].title }}
                    <span
                      v-if="
                        temp.manifest.spec.schema.configuration[index].required
                      "
                      class="required"
                    >
                      Required
                    </span>
                  </label>
                  <input
                    type="text"
                    :id="`preview-${index}`"
                    :placeholder="
                      temp.manifest.spec.schema.configuration[index].placeholder
                    "
                    :required="
                      temp.manifest.spec.schema.configuration[index].required
                    "
                  />
                  <p
                    v-if="temp.manifest.spec.schema.configuration[index].help !== ''"
                    class="inputWrapper__help"
                  >
                    {{ temp.manifest.spec.schema.configuration[index].help }}
                  </p>
                </div>
              </form>
            </div>
          </div>
        </li>
      </ul>
    </section>
    <ModalWindow
      v-if="isDeleteDisplayed"
      :hasCloseButton="true"
      :hasPadding="true"
      @close="closeDelete"
    >
      <template #title>Delete Template</template>
      <template #content>
        <ConfirmDeleteTemplate :id="temp.id" @close="closeDelete" />
      </template>
    </ModalWindow>
    <ModalWindow
      v-if="isDefinitionDisplayed"
      :isUnlimited="true"
      :hasCloseButton="true"
      @close="closeExperimentDefinition"
    >
      <template #title>Experiment Definition</template>
      <template #content>
        <JsonViewer :json="JSON.stringify(temp.manifest.spec.template, null, 2)" />
      </template>
    </ModalWindow>
  </article>
  <NoData v-else message="We couldn't find an experiment with this ID." />
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";
import { shortenUuid } from "@/utils/strings";
import { useStore } from "@nanostores/vue";

import { template, fetchTemplate } from "@/stores/templates";

import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import TagList from "@/components/_ui/TagList.vue";
import TimeAgo from "@/components/_ui/TimeAgo.vue";
import JsonViewer from "@/components/_ui/JsonViewer.vue";

const isLoading = ref(true);
const id = ref<string | undefined>(undefined);
const temp = useStore(template);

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

const setMetaData = () => {
  let title = "Template · Reliably";
  if (temp.value !== undefined && temp.value !== null) {
    title = `${temp.value.manifest.metadata.name} · Reliably`;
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

const isDefinitionDisplayed = ref<boolean>(false);
const displayExperimentDefinition = () => {
  isDefinitionDisplayed.value = true;
};
const closeExperimentDefinition = () => {
  isDefinitionDisplayed.value = false;
};

const isDeleteDisplayed = ref<boolean>(false);

const displayDelete = () => {
  isDeleteDisplayed.value = true;
};
const closeDelete = () => {
  isDeleteDisplayed.value = false;
};

onMounted(async () => {
  isLoading.value = true;
  getCurrentId();
  await getTemplate();
  setMetaData();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
.templateView {
  > section + section {
    margin-top: var(--space-large);
  }

  .templateInfo {
    dl {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      margin: 0;
      padding: var(--space-small);

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);

      > div {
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
    }
  }

  .templateConfiguration {
    &__header {
      display: flex;

      > div:last-child {
        margin-left: auto;
      }
    }
    .templateFields {
      margin-top: var(--space-medium);

      .templateField + .templateField {
        margin-top: var(--space-medium);
      }

      .templateField {
        padding: var(--space-small);

        background-color: var(--section-background);
        border-radius: var(--border-radius-m);

        h3 {
          font-family: var(--monospace-font);
        }

        > div {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: var(--space-medium);

          > div:first-child {
            padding-right: var(--space-medium);

            border-right: 0.1rem solid var(--section-separator-color);
          }

          > div:last-child {
            .form {
              margin-top: var(--space-medium);
              padding: var(--space-small);

              border: 0.1rem solid var(--section-separator-color);
              border-radius: var(--border-radius-s);
            }
          }
        }
      }
    }
  }
}
</style>
