<template>
  <div class="userProfile">
    <div class="userProfile__user form">
      <h2>You</h2>
      <p>Your personal information</p>
      <div class="inputWrapper">
        <label for="username">Username</label>
        <input
          type="text"
          id="username"
          name="username"
          v-model="username"
          readonly
        />
      </div>
      <div class="inputWrapper">
        <label for="email">Email</label>
        <input type="text" id="email" name="email" v-model="email" readonly />
      </div>
    </div>
    <div class="userProfile__orgs">
      <h2>Organizations</h2>
      <p>The organizations you belong to</p>
      <ul>
        <li v-for="o in orgs" :key="o.id">{{ o.name }}</li>
      </ul>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";

import { useStore } from "@nanostores/vue";
import { user } from "@/stores/user";
import type { Organization } from "@/types/user";

const you = useStore(user);

const username = ref<string>("");
const email = ref<string>("");
const orgs = ref<Organization[]>([]);

onMounted(() => {
  username.value = you.value.profile.username;
  email.value = you.value.profile.email;
  you.value.orgs.forEach((o) => {
    orgs.value.push(o);
  });
});
</script>

<style lang="scss" scoped>
.userProfile {
  &__orgs {
    margin-top: var(--space-large);
  }

  h2 + p {
    margin-top: calc(-1 * var(--space-small));

    color: var(--text-color-dim);
    font-size: 1.8rem;
    font-weight: 500;
  }
}
</style>
