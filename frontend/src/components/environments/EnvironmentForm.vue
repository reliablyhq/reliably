<template>
  <form class="environmentForm form">
    <fieldset>
      <div class="inputWrapper">
        <label for="environmentName">
          Environment name <span class="required">Required</span>
        </label>
        <input
          type="text"
          name="environmentName"
          id="environmentName"
          v-model="environmentName"
          required
        />
      </div>
    </fieldset>
    <fieldset class="environmentVars">
      <legend>Environment Variables</legend>
      <div class="inputWrapper">
        <div class="environmentVars__labels">
          <span id="varName">Name</span>
          <span id="varValue">Value</span>
        </div>
        <div
          v-for="(v, index) in envVars"
          class="environmentVars__item"
          :key="index"
        >
          <input
            type="text"
            aria-labelledby="varName"
            v-model="envVars[index].var_name"
          />
          <input
            type="text"
            aria-labelledby="varValue"
            v-model="envVars[index].value"
          />

          <button
            class="envVarButton"
            :class="{ 'envVarButton--hidden': hideRemoveVar }"
            @click.prevent="removeVar(index)"
          >
            <span class="screen-reader-text">Remove this variable</span>
            <MinusIcon />
          </button>
          <button
            class="envVarButton"
            v-if="index === envVars.length - 1"
            @click.prevent="addVar"
          >
            <span class="screen-reader-text">Add a variable</span>
            <PlusIcon />
          </button>
        </div>
      </div>
    </fieldset>
    <fieldset class="environmentVars">
      <legend>Environment Secrets</legend>
      <div class="inputWrapper">
        <div class="environmentVars__labels">
          <span id="secretType">Type</span>
          <span id="secretName">Name or Path</span>
          <span id="secretValue">Value</span>
        </div>
        <div
          v-for="(s, index) in envSecrets"
          class="environmentVars__item"
          :key="index"
        >
          <select
            v-model="envSecretsTypes[index]"
            aria-labelledby="secretType"
            @change="onSecretTypeChange(index)"
          >
            <option value="var">Variable</option>
            <option value="path">Path</option>
          </select>
          <input
            v-if="envSecretsTypes[index] === 'path'"
            type="text"
            v-model="envSecrets[index].path"
            aria-labelledby="secretName"
          />
          <input
            v-else
            type="text"
            v-model="envSecrets[index].var_name"
            aria-labelledby="secretName"
          />
          <input
            v-if="envSecretsTypes[index] === 'var'"
            type="text"
            v-model="envSecrets[index].value"
            aria-labelledby="secretValue"
          />
          <textarea
            v-else-if="envSecretsTypes[index] === 'path'"
            v-model="envSecrets[index].value"
            aria-labelledby="secretValue"
            placeholder="Paste file content"
          ></textarea>

          <button
            class="envVarButton"
            :class="{ 'envVarButton--hidden': hideRemoveSecret }"
            @click.prevent="removeSecret(index)"
          >
            <span class="screen-reader-text">Remove this secret</span>
            <MinusIcon />
          </button>
          <button
            class="envVarButton"
            v-if="index === envSecrets.length - 1"
            @click.prevent="addSecret"
          >
            <span class="screen-reader-text">Add a secret</span>
            <PlusIcon />
          </button>
        </div>
      </div>
    </fieldset>
    <fieldset>
      <div class="inputWrapper">
        <button
          @click.prevent="proceed"
          :disabled="isSubmitDisabled"
          class="button button--primary"
        >
          Create environment
        </button>
      </div>
    </fieldset>
  </form>
</template>

<script setup lang="ts">
import { ref, computed } from "vue";
import type { Environment, Var, Secret } from "@/types/environments";
import { createEnvironment } from "@/stores/environments";
import { generateKey } from "@/utils/strings";
import { hasProp } from "@/utils/objects";

import PlusIcon from "@/components/svg/PlusIcon.vue";
import MinusIcon from "@/components/svg/MinusIcon.vue";

const environmentName = ref<string>("");

// Environment Variables
const envVars = ref<Var[]>([{ var_name: "", value: "" }]);

const hideRemoveVar = computed<boolean>(() => {
  return envVars.value.length < 2;
});

const addVar = () => {
  envVars.value.push({ var_name: "", value: "" });
};

const removeVar = (index: number) => {
  envVars.value.splice(index, 1);
};

// Environment Secrets
const envSecrets = ref<Secret[]>([
  {
    var_name: "",
    value: "",
    key: generateKey(32),
  },
]);

const envSecretsTypes = ref<string[]>(["var"]);

const hideRemoveSecret = computed<boolean>(() => {
  return envSecrets.value.length < 2;
});

const addSecret = () => {
  envSecrets.value.push({
    value: "",
    key: generateKey(32),
  });
  envSecretsTypes.value.push("var");
};

function onSecretTypeChange(index: number) {
  let secret = envSecrets.value[index];
  if (envSecretsTypes.value[index] === "var") {
    const current = secret.path;
    secret.var_name = current;
    delete secret.path;
  } else if (envSecretsTypes.value[index] === "path") {
    const current = secret.var_name;
    secret.path = current;
    delete secret.var_name;
  }
}

const removeSecret = (index: number) => {
  envSecrets.value.splice(index, 1);
  envSecretsTypes.value.splice(index, 1);
};

const isSubmitDisabled = computed<boolean>(() => {
  if (environmentName.value === "") {
    return true;
  } else {
    return false;
  }
});

function filterVars() {
  envVars.value = envVars.value.filter((v) => {
    return v.value !== "" && v.var_name !== "";
  });
}

function filterSecrets() {
  envSecrets.value = envSecrets.value.filter((s) => {
    if (s.value === "") {
      return false;
    } else if (hasProp(s, "var_name")) {
      return s.var_name !== "";
    } else if (hasProp(s, "path")) {
      return s.path !== "";
    }
  });
}

const proceed = async () => {
  await filterVars();
  await filterSecrets();
  let environment: Environment = {
    name: environmentName.value,
    envvars: envVars.value,
    secrets: envSecrets.value,
  };
  await createEnvironment(environment);
};
</script>

<style lang="scss" scoped>
.environmentForm {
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

  .environmentVars {
    &__labels {
      display: flex;
      gap: 0.6rem;
      margin-bottom: 0.6rem;

      > span {
        flex: 0 1 auto;
        flex-shrink: 0;
        width: 12rem;
      }
    }
    &__item {
      display: flex;
      align-items: center;
      gap: 0.6rem;

      &:not(:nth-child(2)) {
        margin-top: var(--space-small);
      }

      label,
      input[type="text"],
      textarea {
        flex: 0 1 auto;
        margin-bottom: 0;
        width: 12rem;
      }

      textarea {
        align-self: flex-start;
      }

      select {
        flex-shrink: 0;
        width: 12rem;
      }

      .envVarButton {
        display: flex;
        align-items: center;
        justify-content: center;
        height: 2.6rem;
        width: 2.6rem;
        margin-left: 0.6rem;
        // padding: 0;

        background-color: var(--grey-300);
        border: none;
        border-radius: 50%;
        cursor: pointer;

        svg {
          height: 1.8rem;
        }

        &:hover {
          background-color: var(--grey-400);
        }

        &--hidden {
          pointer-events: none;
          visibility: hidden;
        }
      }
    }
  }
}
</style>
