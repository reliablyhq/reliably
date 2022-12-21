<template>
  <div class="emptyDashboard">
    <AlertCircle />
    <div v-if="reason === 'noExecutions'">
      <p>You don't seem to have any recent executions.</p>
      <p>
        You can run one of your
        <a href="/experiments/">existing experiments</a>, or use Reliably
        starters to quickly generate easy-to-run verifications.
      </p>
      <p class="emptyDashboard__actions">
        <a class="button button--secondary" href="/experiments/starters/">
          Create a verification
        </a>
      </p>
      <p class="text-center">
        Need more help? <a href="https://reliably.com/docs">Read the docs</a>.
      </p>
    </div>
    <div v-else>
      <p>You don't seem to have any experiments yet.</p>
      <p>
        Get started by importing an existing Chaos Toolkit experiment, or use
        Reliably starters to quickly generate easy-to-run verifications.
      </p>
      <p class="emptyDashboard__actions">
        <a class="button button--primary" href="/experiments/new/">
          Import an experiment
        </a>
        <a class="button button--secondary" href="/experiments/starters/">
          Create a verification
        </a>
      </p>
      <p class="text-center">
        Need more help? <a href="https://reliably.com/docs/">Read the docs</a>.
      </p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs } from "vue";
import AlertCircle from "@/components/svg/AlertCircle.vue";

const props = defineProps<{
  reason?: string;
}>();

const { reason } = toRefs(props);
</script>

<style lang="scss" scoped>
.emptyDashboard {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: calc(100vh - 15rem);

  background-color: var(--grey-100);
  border-radius: var(--border-radius-s);

  color: var(--text-color-dim);

  svg {
    height: 3.6rem;
    margin-bottom: var(--space-small);
  }

  p {
    max-width: 60rem;
  }

  &__actions {
    display: flex;
    justify-content: center;
    gap: var(--space-medium);
  }
}
</style>
