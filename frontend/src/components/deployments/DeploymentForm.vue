<template>
  <form class="deploymentForm form">
    <fieldset>
      <legend>Deployment</legend>
      <div class="inputWrapper">
        <label for="deploymentName">
          Deployment name <span class="required">Required</span>
        </label>
        <input
          type="text"
          name="deploymentName"
          id="deploymentName"
          v-model="deploymentName"
          required
        />
      </div>
    </fieldset>
    <fieldset>
      <legend>Definition</legend>
      <div class="inputWrapper">
        <label for="type">Type <span class="required">Required</span></label>
        <select name="type" id="type" v-model="definitionType" required>
          <option value="">Select deployment type</option>
          <option v-if="supports('github')" value="github">GitHub</option>
          <option v-if="supports('cloud')" value="reliably_cloud">
            Reliably Cloud
          </option>
          <option v-if="supports('cli')" value="reliably_cli">
            Reliably CLI
          </option>
          <option v-if="supports('docker')" value="container">Docker</option>
        </select>
      </div>
      <template v-if="definitionType === 'github'">
        <div class="inputWrapper">
          <label for="deploymentRepo">
            Repository <span class="required">Required</span>
          </label>
          <input
            type="url"
            name="deploymentRepo"
            id="deploymentRepo"
            v-model="definitionRepo"
            required
          />
          <p class="inputWrapper__help">A repository URL</p>
        </div>
        <div class="inputWrapper">
          <label for="deploymentBranch">
            Branch <span class="required">Required</span>
          </label>
          <input
            type="text"
            name="deploymentBranch"
            id="deploymentBranch"
            v-model="definitionBranch"
            required
          />
          <p class="inputWrapper__help">
            An existing branch in your target repository
          </p>
        </div>
        <div class="inputWrapper">
          <label for="deploymentUsername">
            Username <span class="required">Required</span>
          </label>
          <input
            type="text"
            name="deploymentUsername"
            id="deploymentUsername"
            v-model="definitionUsername"
            required
          />
          <p class="inputWrapper__help">
            A GitHub username with access to the repository
          </p>
        </div>
        <div class="inputWrapper">
          <label for="deploymentToken">
            Token <span class="required">Required</span>
          </label>
          <input
            type="text"
            name="deploymentToken"
            id="deploymentToken"
            v-model="definitionToken"
            autocomplete="off"
            required
          />
          <p class="inputWrapper__help">
            A token granting access to the repository
          </p>
        </div>
      </template>
      <template v-else-if="definitionType === 'container'">
        <div class="inputWrapper">
          <label for="dockerName">
            Docker image name <span class="required">Required</span>
          </label>
          <input
            type="string"
            name="dockerName"
            id="dockerName"
            v-model="definitionImageName"
            required
          />
          <p class="inputWrapper__help">
            The name of the Docker image this deployment will be targeting
          </p>
        </div>
      </template>
      <div class="inputWrapper">
        <button
          @click.prevent="proceed"
          :disabled="isSubmitDisabled"
          class="button button--primary"
        >
          Create deployment
        </button>
      </div>
    </fieldset>
  </form>
</template>

<script setup lang="ts">
import { toRefs, ref, computed } from "vue";
import type { Deployment } from "@/types/deployments";
import { createDeployment } from "@/stores/deployments";

const props = defineProps<{
  supported: string[];
}>();
const { supported } = toRefs(props);

function supports(type: string): boolean {
  return supported.value.includes(type);
}

const deploymentName = ref<string>("");
const definitionType = ref<string>("");
const definitionRepo = ref<string>("");
const definitionBranch = ref<string>("main");
const definitionUsername = ref<string>("");
const definitionToken = ref<string>("");
const definitionImageName = ref<string>("");

const isSubmitDisabled = computed<boolean>(() => {
  if (definitionType.value === "") {
    return true;
  } else if (definitionType.value === "github") {
    return (
      deploymentName.value === "" ||
      definitionRepo.value === "" ||
      definitionBranch.value === "" ||
      definitionUsername.value === "" ||
      definitionToken.value === ""
    );
  } else if (definitionType.value === "container") {
    return deploymentName.value === "" || definitionImageName.value === "";
  } else if (definitionType.value === "reliably_cloud") {
    return deploymentName.value === "";
  } else if (definitionType.value === "reliably_cli") {
    return deploymentName.value === "";
  } else {
    return true;
  }
});

const proceed = async () => {
  let deployment: Deployment = {
    name: deploymentName.value,
    definition: {
      type: definitionType.value,
    },
  };
  if (definitionType.value === "github") {
    deployment.definition = {
      type: definitionType.value,
      repo: definitionRepo.value,
      branch: definitionBranch.value,
      username: definitionUsername.value,
      token: definitionToken.value,
    };
  } else if (definitionType.value === "container") {
    deployment.definition = {
      type: definitionType.value,
      image: definitionImageName.value,
    };
  }
  await createDeployment(deployment);
};
</script>

<style lang="scss" scoped>
.deploymentForm {
  position: relative;

  display: flex;
  flex-direction: column;
  gap: var(--space-medium);
  margin-right: auto;
  margin-left: auto;
  padding: var(--space-medium);
  width: 50rem;
  max-width: 100%;

  background-color: var(--section-background);
  border-radius: var(--border-radius-m);

  color: var(--text-color-bright);
}
</style>
