<template>
  <article class="notification">
    <h3>{{ n.title }}</h3>
    <p>{{ n.message }}</p>
    <button @click.prevent="close">
      <span class="screen-reader-text">Close</span>
      <CloseIcon />
    </button>
  </article>
</template>

<script setup lang="ts">
import { toRefs } from "vue";
import CloseIcon from "@/components/svg/CloseIcon.vue";

import { notifications, removeNotification } from "@/stores/notifications";

import type { Notification } from "@/types/ui-types";

const props = defineProps<{
  n: Notification;
}>();

const { n } = toRefs(props);

const emit = defineEmits(["update-notifications"]);

const close = () => {
  removeNotification(n.value.id!);
  // Because notifications, being an array, don't seem to be reactive and
  // auto-update the list.
  emit("update-notifications");
};
</script>

<style lang="scss" scoped>
@use "../../styles/abstracts/mixins" as *;
.notification {
  position: relative;

  width: 100%;

  padding: var(--space-small);

  background-color: hsla(240, 3.7%, 15.88%, 0.9);
  border-radius: var(--border-radius-s);

  color: var(--grey-200);

  transform: translateY(-100%);

  h3 {
    margin-bottom: 0;

    color: var(--grey-100);
    font-size: 1.6rem;
  }

  p {
    font-size: 1.4rem;
  }

  button {
    position: absolute;
    top: -0.6rem;
    left: -0.6rem;

    display: flex;
    align-items: center;
    justify-content: center;
    height: 1.8rem;
    width: 1.8rem;
    padding: 0;

    background-color: var(--grey-900);
    border: 0.1rem solid var(--grey-700);
    border-radius: 50%;
    cursor: pointer;
    opacity: 0;
    pointer-events: none;

    color: var(--grey-300);

    svg {
      height: 1.2rem;
    }
  }

  &::after {
    @include shadow;
  }

  &:hover {
    button {
      opacity: 1;
      pointer-events: all;
    }
  }
}
</style>
