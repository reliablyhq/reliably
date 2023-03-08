<template>
  <li class="notification" :class="classObject">
    <article>
      <div v-if="n.type !== undefined" class="notification__icon">
        <NotificationError v-if="n.type === 'error'" />
        <NotificationWarning v-if="n.type === 'warning'" />
        <NotificationSuccess v-if="n.type === 'success'" />
      </div>
      <div class="notification__text">
        <h3>{{ n.title }}</h3>
        <p>{{ n.message }}</p>
      </div>
      <button @click.prevent="close">
        <span class="screen-reader-text">Close</span>
        <CloseIcon />
      </button>
    </article>
  </li>
</template>

<script setup lang="ts">
import { toRefs, ref, computed } from "vue";
import CloseIcon from "@/components/svg/CloseIcon.vue";
import NotificationError from "@/components/svg/NotificationErrorIcon.vue";
import NotificationWarning from "@/components/svg/NotificationWarningIcon.vue";
import NotificationSuccess from "@/components/svg/NotificationSuccessIcon.vue";

import { removeNotification } from "@/stores/notifications";

import type { Notification } from "@/types/ui-types";

const props = defineProps<{
  n: Notification;
}>();

const { n } = toRefs(props);

const isClosing = ref<boolean>(false);

const classObject = computed(() => ({
  "notification--closing": isClosing.value,
  "notification--error": n.value.type !== undefined && n.value.type === "error",
  "notification--warning":
    n.value.type !== undefined && n.value.type === "warning",
  "notification--success":
    n.value.type !== undefined && n.value.type === "success",
}));

const close = () => {
  removeNotification(n.value.id!);
};
</script>

<style lang="scss" scoped>
@use "../../styles/abstracts/mixins" as *;
.notification {
  --notificationColor: var(--grey-100);
  // --notificationBackground: hsla(240, 3.7%, 15.88%, 0.9);

  article {
    position: relative;

    display: flex;
    width: 100%;

    padding: var(--space-small);

    // background-color: hsla(240, 3.7%, 15.88%, 0.9);
    background: linear-gradient(
      to right,
      var(--notificationColor) -60%,
      hsla(240, 3.7%, 15.88%, 0.9) 10rem
    );
    border-radius: var(--border-radius-s);

    color: var(--grey-200);

    transition: opacity 0.5s ease-in-out;

    h3 {
      margin-bottom: 0;

      color: var(--notificationColor);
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

      transition: opacity 0.3s ease-in-out;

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

  &__icon {
    display: flex;
    flex: 1 0 auto;
    align-items: center;
    width: 4rem;

    svg {
      height: 2.4rem;
      color: var(--notificationColor);
    }
  }

  &--error {
    --notificationColor: rgb(255, 60, 88);
  }

  &--success {
    --notificationColor: var(--green-400);
  }

  &--warning {
    --notificationColor: var(--yellow-500);
  }
}
</style>
