<template>
  <details class="organizationSwitcher" ref="switcherRef">
    <summary>{{ currentOrganizationName }} <ChevronDown /></summary>
    <ul class="organizationSwitcher__list list-reset">
      <li v-for="(o, index) in organizations" :key="index">
        <button @click="switchOrganization(o.id)">
          {{ o.name }}
          <span
            v-if="o.name === currentOrganizationName"
            class="currentOrganizationMarker"
          >
            Current
          </span>
        </button>
      </li>
    </ul>
  </details>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { onClickOutside } from "@vueuse/core";

import { user, changeOrganization, organizationToken } from "@/stores/user";
import ChevronDown from "@/components/svg/ChevronDown.vue";

const organizations = ref<{ name: string; id: string }[]>([]);
const currentOrganizationName = ref<string>("");

const switchOrganization = async (id: string) => {
  await changeOrganization(id);
  location.replace("/");
};

const switcherRef = ref();

onClickOutside(switcherRef, (event) => {
  switcherRef.value.removeAttribute("open");
});

onMounted(async () => {
  let u = user.get();
  await u.orgs.forEach((o) => {
    organizations.value.push({
      name: o.name,
      id: o.id,
    });
    if (o.id === organizationToken.get()) {
      currentOrganizationName.value = o.name;
    }
  });
});
</script>

<style lang="scss" scoped>
.organizationSwitcher {
  position: relative;

  margin-left: var(--space-medium);

  summary {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    height: 2.4rem;
    padding: 0.6rem;

    background-color: var(--switcher-summary-background);
    border-radius: var(--border-radius-s);
    cursor: pointer;
    list-style: none;

    font-weight: 700;

    &:hover {
      background-color: var(--switcher-summary-background-hover);
    }

    svg {
      height: 1.8rem;
    }
  }

  ul {
    position: absolute;
    top: 0;
    left: 0;
    z-index: 9;

    min-width: 20rem;
    padding: 0.6rem;

    background-color: var(--switcher-background);
    border: 1px solid var(--switcher-border-color);
    border-radius: var(--border-radius-s);

    &::after {
      // Inspiration for this shadow and the way it's animated comes from
      // these two articles:
      // https://tobiasahlin.com/blog/layered-smooth-box-shadows/
      // https://tobiasahlin.com/blog/how-to-animate-box-shadow/
      // The shadow itself was generated using https://shadows.brumm.af/
      content: "";

      position: absolute;
      z-index: -1;
      top: 0;
      left: 0;

      display: block;
      height: 100%;
      width: 100%;

      border-radius: var(--border-radius-s);
      box-shadow: 0px 0.2px 0.2px rgba(0, 0, 0, 0.042),
        0px 0.4px 0.5px rgba(0, 0, 0, 0.061), 0px 0.7px 1px rgba(0, 0, 0, 0.075),
        0px 1.2px 1.8px rgba(0, 0, 0, 0.089),
        0px 2.1px 3.3px rgba(0, 0, 0, 0.108), 0px 5px 8px rgba(0, 0, 0, 0.15);
      opacity: 1;

      transition: opacity 0.3s ease-in-out;
    }

    button {
      display: flex;
      align-items: center;
      padding: 0.6rem;
      width: calc(100% - 1.2rem);

      background-color: transparent;
      border: none;
      border-radius: var(--border-radius-s);
      cursor: pointer;

      font-size: 1.6rem;
      text-align: left;

      &:hover {
        background-color: var(--switcher-button-hover);
      }

      .currentOrganizationMarker {
        display: inline-block;
        margin-left: auto;
        padding: 0.1rem 0.2rem;

        background-color: var(--current-organization-background);
        border-radius: var(--border-radius-s);

        color: var(--current-organization-text);
        font-size: 1.4rem;
      }
    }
  }
}
</style>
