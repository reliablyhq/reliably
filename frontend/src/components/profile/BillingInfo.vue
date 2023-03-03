<template>
  <div class="billing">
    <div class="billingCurrent">
      <p>
        Your organization <strong>{{ currentOrganizationName }}</strong> is
        currently using a
        <strong class="billingCurrent__plan"
          >{{ currentSubscription.plan.name }} Plan</strong
        >
      </p>
      <button
        v-if="currentSubscription.plan.name === 'free'"
        @click="displayModal"
        class="button button--primary"
      >
        Switch to a paid plan
      </button>
      <button
        v-if="
          currentSubscription.plan.name === 'start' ||
          currentSubscription.plan.name === 'scale'
        "
        @click="displayModal"
        class="button button--primary"
      >
        Upgrade
      </button>
    </div>

    <section class="billingUsage">
      <h2>Remaining Resources</h2>
      <dl>
        <div>
          <dt>Custom Experiments</dt>
          <dd v-html="remaining.experiments"></dd>
        </div>
        <div>
          <dt>
            Cloud Experiments Minutes
            <span
              class="hasTooltip hasTooltip--bottom-center"
              aria-label="Reset on each billing period"
              label="Reset on each billing period"
            >
              <HelpCircle />
            </span>
          </dt>
          <dd v-html="remaining.minutes"></dd>
        </div>
        <div>
          <dt>Team Members</dt>
          <dd v-html="remaining.members"></dd>
        </div>
      </dl>
    </section>
    <ModalWindow
      v-if="isModalDisplayed"
      :isUnlimited="true"
      :hasCloseButton="true"
      :hasPadding="false"
      @close="closeModal"
    >
      <template #title>{{ modalTitle }}</template>
      <template #content>
        <PlanUpgrade
          :from="currentSubscription.plan.name"
          @close="closeModal"
        />
      </template>
    </ModalWindow>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from "vue";

import { useStore } from "@nanostores/vue";
import { organizationName, setOrganizationName } from "@/stores/user";
import { current, fetchCurrentSubscription } from "@/stores/subscriptions";

import ModalWindow from "@/components/_ui/ModalWindow.vue";
import PlanUpgrade from "@/components/profile/PlanUpgrade.vue";
import HelpCircle from "@/components/svg/HelpCircle.vue";

import type { RemainingForUi } from "@/types/subscriptions";

const currentOrganizationName = useStore(organizationName);
const currentSubscription = useStore(current);

const remaining = computed<RemainingForUi>(() => {
  const plan = currentSubscription.value.plan.name;

  if (plan === "free") {
    return {
      experiments: `<strong>${currentSubscription.value.plan.remaining.experiments}</strong>/5`,
      minutes: `<strong>${currentSubscription.value.plan.remaining.minutes}</strong>/180`,
      members: `<strong>${currentSubscription.value.plan.remaining.members}</strong>/1`,
    };
  } else if (plan === "start") {
    return {
      experiments: "<strong>Unlimited</strong>",
      minutes: `<strong>${currentSubscription.value.plan.remaining.minutes}</strong>/300`,
      members: `<strong>${currentSubscription.value.plan.remaining.members}</strong>/3`,
    };
  } else if (plan === "scale") {
    return {
      experiments: "<strong>Unlimited</strong>",
      minutes: "<strong>Unlimited</strong>",
      members: `<strong>${currentSubscription.value.plan.remaining.members}</strong>/5`,
    };
  } else {
    return {
      experiments:
        currentSubscription.value.plan.remaining.experiments.toString(),
      minutes: currentSubscription.value.plan.remaining.minutes.toString(),
      members: currentSubscription.value.plan.remaining.members.toString(),
    };
  }
});

const isModalDisplayed = ref<boolean>(false);
function displayModal() {
  isModalDisplayed.value = true;
}
function closeModal() {
  isModalDisplayed.value = false;
}
const modalTitle = computed<string>(() => {
  if (currentSubscription.value.plan.name === "free") {
    return "Switch to a paid plan";
  } else {
    return "Upgrade your plan";
  }
});

onMounted(async () => {
  if (currentOrganizationName.value === "") {
    await setOrganizationName();
  }
  await fetchCurrentSubscription();
});
</script>

<style lang="scss">
.billing {
  .billingCurrent {
    display: flex;
    align-items: center;
    margin-bottom: var(--space-medium);

    color: var(--text-color-dim);
    font-size: 2.4rem;

    &__plan {
      text-transform: capitalize;
    }

    strong {
      color: var(--text-color);
    }

    button {
      margin-left: auto;
    }
  }

  .billingUsage {
    dl {
      display: flex;
      gap: var(--space-medium);
      padding: var(--space-small);
      background-color: var(--section-background);
      border-radius: var(--border-radius-s);

      > div {
        flex: 1;
      }

      > div + div {
        padding-left: var(--space-small);
        border-left: 1px solid var(--section-separator-color);
      }

      dt {
        color: var(--text-color-dim);
        font-size: 1.4rem;
        text-transform: uppercase;

        span {
          text-transform: none;

          svg {
            height: 1.4rem;
          }
        }
      }

      dd {
        strong {
          color: var(--text-color-bright);
          font-size: 2.4rem;
          font-weight: 700;
        }
      }
    }
  }
}
</style>
