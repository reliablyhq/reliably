<template>
  <section
    class="notifications"
    :class="{ 'notifications--hidden': notifs.length === 0 }"
  >
    <h2>
      Notifications <span>{{ notifs.length }}</span>
    </h2>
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
@use "../../styles/abstracts/mixins" as *;

.notifications {
  @include shadow;

  position: fixed;
  top: var(--space-large);
  right: var(--space-small);
  left: unset;
  z-index: 99;

  padding: var(--space-small);
  height: auto;
  width: 32rem;
  max-width: 90vw;

  background-color: white;
  border-radius: var(--border-radius-m);

  transition: transform 0.3s ease-in-out;

  h2 {
    display: flex;
    justify-content: space-between;
    margin-bottom: 0;

    span {
      display: grid;
      place-items: center;
      height: 2.4rem;
      width: 2.4rem;

      background-color: var(--red-500);
      border-radius: 50%;

      color: white;
      font-size: 1.4rem;
      font-weight: 400;
      text-align: center;
    }
  }

  ul {
    // pointer-events: none;

    display: grid;
    grid-template-columns: 1fr;
    gap: var(--space-small);
    height: 0;
    margin-top: var(--space-small);
    overflow: hidden;

    li {
      position: relative;

      display: flex;
      align-items: flex-end;
      height: auto;
    }

    &:hover {
      li {
        max-height: 20rem;

        opacity: 1;

        transform: scale(1);
        transition: all 0.3s ease-in-out 0.3s;
      }
    }
  }

  &--hidden {
    transform: translateX(200%);
  }

  &:hover {
    ul {
      height: auto;
      max-height: 80vh;
      overflow-y: auto;
    }
  }
}
</style>
