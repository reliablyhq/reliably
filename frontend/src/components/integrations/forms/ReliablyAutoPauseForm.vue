<template>
    <form class="integrationForm form">
      <div class="inputWrapper" :class="{ 'inputWrapper--error': !isNameValid }">
        <label for="name">Name (required)</label>
        <input
          type="text"
          name="name"
          id="name"
          v-model="name"
          @blur="onNameBlur"
          placeholder="Autopause Execution"
          required
        />
        <p
          v-if="!isNameValid"
          class="inputWrapper__help inputWrapper__help--error"
        >
          A name for your integration is required.
        </p>
      </div>
      <div
        class="inputWrapper"
      >
        <label for="ssh">After each Steady-State Hypothesis Probe</label>
        <input
          type="checkbox"
          name="ssh"
          id="ssh"
          v-model="sshEnabled"
        />
      </div>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isSSHDurationValid }"
      >
        <label for="sshDuration">Steady-State Hypothesis Pauses Duration in seconds (required)</label>
        <input
          type="number"
          name="sshDuration"
          id="sshDuration"
          v-model="sshDuration"
          @blur="onSSHDurationBlur"
          min="0"
          max="3600"
          value="120"
        />
        <p
          v-if="!isSSHDurationValid"
          class="inputWrapper__help inputWrapper__help--error"
          v-html="invalidSSHDurationMessage"
        ></p>
      </div>
      <div
        class="inputWrapper"
      >
        <label for="methodAction">After each Method Action</label>
        <input
          type="checkbox"
          name="methodAction"
          id="methodAction"
          v-model="methodActionEnabled"
        />
      </div>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isMethodActionDurationValid }"
      >
        <label for="methodActionDuration">Method Action Pauses Duration in seconds (required)</label>
        <input
          type="number"
          name="methodActionDuration"
          id="methodActionDuration"
          v-model="methodActionDuration"
          @blur="onMethodActionDurationBlur"
          min="0"
          max="3600"
          value="120"
        />
        <p
          v-if="!isMethodActionDurationValid"
          class="inputWrapper__help inputWrapper__help--error"
          v-html="invalidMethodActionDurationMessage"
        ></p>
      </div>
      <div
        class="inputWrapper"
      >
        <label for="methodProbe">After each Method Probe</label>
        <input
          type="checkbox"
          name="methodProbe"
          id="methodProbe"
          v-model="methodProbeEnabled"
        />
      </div>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isMethodProbeDurationValid }"
      >
        <label for="methodProbeDuration">Method Probe Pauses Duration in seconds (required)</label>
        <input
          type="number"
          name="methodProbeDuration"
          id="methodProbeDuration"
          v-model="methodProbeDuration"
          @blur="onMethodProbeDurationBlur"
          min="0"
          max="3600"
          value="120"
        />
        <p
          v-if="!isMethodProbeDurationValid"
          class="inputWrapper__help inputWrapper__help--error"
          v-html="invalidMethodProbeDurationMessage"
        ></p>
      </div>
      <div
        class="inputWrapper"
      >
        <label for="rollbacks">After each Rollbacks Action</label>
        <input
          type="checkbox"
          name="rollbacks"
          id="rollbacks"
          v-model="rollbacksEnabled"
        />
      </div>
      <div
        class="inputWrapper"
        :class="{ 'inputWrapper--error': !isRollbacksDurationValid }"
      >
        <label for="rollbacksDuration">Rollback Pauses Duration in seconds (required)</label>
        <input
          type="number"
          name="rollbacksDuration"
          id="rollbacksDuration"
          v-model="rollbacksDuration"
          @blur="onRollbacksDurationBlur"
          min="0"
          max="3600"
          value="120"
        />
        <p
          v-if="!isRollbacksDurationValid"
          class="inputWrapper__help inputWrapper__help--error"
          v-html="invalidRollbacksDurationMessage"
        ></p>
      </div>
      <div class="inputWrapper">
        <button
          @click.prevent="create"
          :disabled="isSubmitDisabled"
          class="button button--primary"
        >
          Create
        </button>
      </div>
    </form>
  </template>
  
  <script setup lang="ts">
  import { ref, computed } from "vue";
  import { createIntegration } from "@/stores/integrations";
  
  import type { Integration } from "@/types/integrations";
  
  const name = ref<string>("");
  const isNameValid = ref<boolean>(true);
  function onNameBlur(): void {
    if (name.value === "") {
      isNameValid.value = false;
    } else {
      isNameValid.value = true;
    }
  }
  
  const rollbacksEnabled = ref<boolean>(true);
  const rollbacksDuration = ref<number>(120);
  const isRollbacksDurationValid = ref<boolean>(true);
  const invalidRollbacksDurationMessage = ref<string>("");
  function onRollbacksDurationBlur(): void {
    if ((rollbacksDuration.value < 0) || (rollbacksDuration.value > 3600)) {
      isRollbacksDurationValid.value = false;
      invalidRollbacksDurationMessage.value = "Pauses can only be between 0 and 3600 seconds";
    } else {
      isRollbacksDurationValid.value = true;
    }
  }

  const sshEnabled = ref<boolean>(true);
  const sshDuration = ref<number>(120);
  const isSSHDurationValid = ref<boolean>(true);
  const invalidSSHDurationMessage = ref<string>("");
  function onSSHDurationBlur(): void {
    if ((sshDuration.value < 0) || (sshDuration.value > 3600)) {
      isSSHDurationValid.value = false;
      invalidSSHDurationMessage.value = "Pauses can only be between 0 and 3600 seconds";
    } else {
      isSSHDurationValid.value = true;
    }
  }
  
  const methodActionEnabled = ref<boolean>(true);
  const methodActionDuration = ref<number>(120);
  const isMethodActionDurationValid = ref<boolean>(true);
  const invalidMethodActionDurationMessage = ref<string>("");
  function onMethodActionDurationBlur(): void {
    if ((methodActionDuration.value < 0) || (methodActionDuration.value > 3600)) {
      isMethodActionDurationValid.value = false;
      invalidMethodActionDurationMessage.value = "Pauses can only be between 0 and 3600 seconds";
    } else {
      isMethodActionDurationValid.value = true;
    }
  }
  
  const methodProbeEnabled = ref<boolean>(true);
  const methodProbeDuration = ref<number>(120);
  const isMethodProbeDurationValid = ref<boolean>(true);
  const invalidMethodProbeDurationMessage = ref<string>("");
  function onMethodProbeDurationBlur(): void {
    if ((methodProbeDuration.value < 0) || (methodProbeDuration.value > 3600)) {
      isMethodProbeDurationValid.value = false;
      invalidMethodProbeDurationMessage.value = "Pauses can only be between 0 and 3600 seconds";
    } else {
      isMethodProbeDurationValid.value = true;
    }
  }
  
  const isCreating = ref<boolean>(false);
  const isSubmitDisabled = computed<boolean>(() => {
    return (
      isCreating.value ||
      !isNameValid.value ||
      name.value === "" ||
      !isMethodProbeDurationValid.value ||
      !isMethodActionDurationValid.value ||
      !isSSHDurationValid.value ||
      !isRollbacksDurationValid.value
    );
  });

  function booleanToString(value: boolean): string {
    if (value) {
        return "1";
    }
    return "0";
  }
  
  async function create(): Promise<void> {
    if (!isSubmitDisabled.value) {
      isCreating.value = true;
      const int: Integration = {
        name: name.value,
        provider: "autopause",
        vendor: "reliably",
        environment: {
          name: name.value,
          envvars: [
            {
              var_name: "RELIABLY_AUTOPAUSE_SSH_ENABLED",
              value: booleanToString(sshEnabled.value)
            },
            {
              var_name: "RELIABLY_AUTOPAUSE_ROLLBACKS_ENABLED",
              value: booleanToString(rollbacksEnabled.value)
            },
            {
              var_name: "RELIABLY_AUTOPAUSE_METHOD_ACTION_ENABLED",
              value: booleanToString(methodActionEnabled.value)
            },
            {
              var_name: "RELIABLY_AUTOPAUSE_METHOD_PROBE_ENABLED",
              value: booleanToString(methodProbeEnabled.value)
            },
            {
              var_name: "RELIABLY_AUTOPAUSE_SSH_DURATION",
              value: rollbacksDuration.value.toString()
            },
            {
              var_name: "RELIABLY_AUTOPAUSE_ROLLBACKS_DURATION",
              value: sshDuration.value.toString()
            },
            {
              var_name: "RELIABLY_AUTOPAUSE_METHOD_ACTION_DURATION",
              value: methodActionDuration.value.toString()
            },
            {
              var_name: "RELIABLY_AUTOPAUSE_METHOD_PROBE_EDURATION",
              value: methodProbeDuration.value.toString()
            },
          ],
          secrets: [],
        },
      };
      await createIntegration(int);
      isCreating.value = false;
    }
  }
  </script>
  