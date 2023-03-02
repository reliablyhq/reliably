<template>
  <p>
    This is the Billing information for your organization
    <strong>{{ currentOrganizationName }}</strong>
  </p>

  <p>
    You are current using the
    <strong>{{ currentSubscription.plan.name }} Plan</strong>
    <button
      class="button button--primary"
      v-if="currentSubscription.plan.name === 'free'"
    >
      Subscribe
    </button>
    <button
      class="button button--primary"
      v-if="
        currentSubscription.plan.name === 'start' ||
        currentSubscription.plan.name === 'scale'
      "
    >
      Upgrade
    </button>
  </p>

  <div>
    <h2>Remaining</h2>
    <ul>
      <li v-for="(thing, index) in remainingKeys" :key="index">
        {{ thing }}:
        {{
          currentSubscription.plan.remaining[thing] >= 0
            ? currentSubscription.plan.remaining[thing]
            : "unlimited"
        }}
      </li>
    </ul>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";

import { useStore } from "@nanostores/vue";
import { organizationName, setOrganizationName } from "@/stores/user";
import { current, fetchCurrentSubscription } from "@/stores/subscriptions";

const currentOrganizationName = useStore(organizationName);
const currentSubscription = useStore(current);

const remainingKeys: string[] = [
  "executions",
  "experiments",
  "minutes",
  "members",
];

onMounted(async () => {
  if (currentOrganizationName.value === "") {
    await setOrganizationName();
  }
  await fetchCurrentSubscription();
});
</script>
