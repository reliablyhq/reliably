<template>
  <section class="notifications">
    <h2 class="screen-reader-text">Notifications</h2>
    <ul class="list-reset">
      <li v-for="(n, index) in notifications" :key="index">
        <NotificationItem :n="n" />
      </li>
    </ul>
  </section>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import NotificationItem from "@/components/_ui/NotificationItem.vue";
import { addNotification } from "@/stores/notifications";
import type { Notification } from "@/types/ui-types";

const notifications = ref<Notification[]>([]);

onMounted(() => {
  notifications.value.push({
    title: "title",
    message: "message",
  });
  notifications.value.push({
    title: "title 2",
    message: "message 2",
  });
  notifications.value.push({
    title: "title 3",
    message: "message",
  });
  notifications.value.push({
    title: "title 4",
    message: "message",
  });
  notifications.value.push({
    title: "title 5",
    message: "message",
  });
  notifications.value.push({
    title: "title 6",
    message: "message",
  });
});
</script>

<style lang="scss" scoped>
.notifications {
  position: fixed;
  bottom: var(--space-small);
  left: calc(50% - 16rem);
  z-index: 99;

  width: 32rem;
  max-width: 90vw;

  ul {
    // display: flex;
    // flex-direction: column-reverse;
    display: grid;
    grid-template-columns: 1fr;
    gap: 0;

    transition: gap 0.3s ease-in-out;

    li {
      position: relative;

      height: auto;
      max-height: 0.6rem;

      transition: max-height 0.3s ease-in-out;

      opacity: 0;

      &:last-child {
        opacity: 1;
      }

      &:nth-last-child(2) {
        opacity: 1;
        transform: scale(0.98);
      }

      &:nth-last-child(3) {
        opacity: 1;
        transform: scale(0.96);
      }

      &:nth-last-child(4) {
        opacity: 1;
        transform: scale(0.94);
      }
    }

    &:hover {
      gap: var(--space-small);

      transition: gap 0.3s ease-in-out 0.3s;
      li {
        max-height: 20rem;

        opacity: 1;

        transform: scale(1);
        transition: all 0.3s ease-in-out 0.3s;
      }
    }
  }
}
</style>
