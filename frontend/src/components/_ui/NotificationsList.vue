<template>
  <section class="notifications">
    <h2 class="screen-reader-text">Notifications</h2>
    <ul class="list-reset" :key="listRefresher">
      <NotificationItem
        v-for="(n, index) in notifs"
        :key="index"
        :n="n"
        @update-notifications="updateNotifications"
      />
    </ul>
  </section>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useStore } from "@nanostores/vue";
import NotificationItem from "@/components/_ui/NotificationItem.vue";
import { notifications } from "@/stores/notifications";

const notifs = useStore(notifications);

const listRefresher = ref(0);
const updateNotifications = () => {
  listRefresher.value++;
};

onMounted(() => {});
</script>

<style lang="scss">
.notifications {
  position: fixed;
  bottom: var(--space-small);
  left: calc(50% - 16rem);
  z-index: 99;

  width: 32rem;
  max-width: 90vw;

  ul {
    display: grid;
    grid-template-columns: 1fr;
    gap: 0;

    transition: gap 0.3s ease-in-out;

    li {
      position: relative;

      display: flex;
      align-items: flex-end;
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
