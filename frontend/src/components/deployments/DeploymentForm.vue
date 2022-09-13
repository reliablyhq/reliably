<template>
  <form class="deploymentForm form">
    <fieldset>
      <legend>Deployment</legend>
      <div class="inputWrapper">
        <label for="deploymentName">Deployment name (required)</label>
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
        <label for="type"> Type (required) </label>
        <select name="type" id="type" v-model="definitionType" required>
          <option value="">Select deployment type</option>
          <option value="github">GitHub</option>
          <option value="gitlab" disabled>GitLab</option>
        </select>
      </div>
      <div class="inputWrapper">
        <label for="deploymentRepo">Repository (required)</label>
        <input
          type="url"
          name="repo"
          id="repo"
          v-model="definitionRepo"
          required
        />
        <p class="inputWrapper__help">A repository URL</p>
      </div>
      <div class="inputWrapper">
        <label for="deploymentRepo">Environment name (required)</label>
        <input
          type="text"
          name="env"
          id="env"
          v-model="definitionEnv"
          required
        />
        <p class="inputWrapper__help">
          Name of the environment where your secrets are stored
        </p>
      </div>
      <div class="inputWrapper">
        <label for="deploymentUser">Username (required)</label>
        <input
          type="text"
          name="user"
          id="user"
          v-model="definitionUser"
          required
        />
        <p class="inputWrapper__help">
          A user with access to the repository and the environment
        </p>
      </div>
      <div class="inputWrapper">
        <label for="deploymentToken">Token (required)</label>
        <input
          type="text"
          name="deploymentToken"
          id="deploymentToken"
          v-model="definitionToken"
          required
        />
        <p class="inputWrapper__help">
          A token granting access to the repository
        </p>
      </div>
      <div class="inputWrapper">
        <button
          @click.prevent="proceed"
          :disabled="isSubmitDisabled"
          class="button button--primary"
        >
          Submit
        </button>
      </div>
    </fieldset>
  </form>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";
import type { Deployment } from "@/types/deployments";
import { createDeployment } from "@/stores/deployments";

const deploymentName = ref<string>("");
const definitionType = ref<string>("");
const definitionRepo = ref<string>("");
const definitionEnv = ref<string>("");
const definitionUser = ref<string>("");
const definitionToken = ref<string>("");

const isSubmitDisabled = computed<boolean>(() => {
  return (
    deploymentName.value === "" ||
    definitionType.value === "" ||
    definitionRepo.value === "" ||
    definitionEnv.value === "" ||
    definitionUser.value === "" ||
    definitionToken.value === ""
  );
});

const proceed = () => {
  let deployment: Deployment = {
    name: deploymentName.value,
    definition: {
      type: definitionType.value,
      repo: definitionRepo.value,
      name: definitionEnv.value,
      username: definitionUser.value,
      token: definitionToken.value,
    },
  };
  createDeployment(deployment);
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
