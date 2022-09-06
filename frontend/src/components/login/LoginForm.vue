<template>
  <section class="login" :class="{ 'login--error': hasLoginFailed }">
    <ReliablyLogo class="logo" />
    <button
      class="loginButton loginButton--github button"
      @click.prevent="loginSubmitHandler('github')"
    >
      <GithubLogo />
      Log in with GitHub
    </button>
    <button
      class="loginButton loginButton--google button"
      @click.prevent="loginSubmitHandler('google')"
    >
      <GoogleG />
      Log in with Google
    </button>
    <p v-if="hasLoginFailed" class="login__error">
      We couldn't log you in. Please try again.
    </p>
  </section>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { useStore } from "@nanostores/vue";
import { isLoggedIn, authenticationToken, tryLogin } from "@/stores/user";

import GithubLogo from "@/components/svg/GithubLogo.vue";
import GoogleG from "@/components/svg/GoogleG.vue";
import ReliablyLogo from "@/components/svg/ReliablyLogo.vue";

const hasLoginFailed = ref(false);
const isUserLoggedIn = useStore(isLoggedIn);
const userToken = useStore(authenticationToken);

const loginSubmitHandler = async (provider: string) => {
  await tryLogin(provider);

  if (isUserLoggedIn && userToken.value) {
    console.log("loggedin");
    hasLoginFailed.value = false;
    location.replace("/");
  } else {
    hasLoginFailed.value = true;
  }
};
</script>

<style lang="scss" scoped>
.login {
  position: relative;

  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-medium);
  padding: var(--space-large);
  width: 40rem;
  max-width: 100%;

  background-color: var(--section-background);
  border-radius: var(--border-radius-m);

  color: var(--text-color-bright);

  &--error {
    background-color: var(--pink-100);
    outline: 0.2rem solid var(--pink-500);
  }

  .logo {
    width: 20rem;
  }

  .loginButton {
    display: flex;
    align-items: center;

    svg {
      height: 2rem;
      margin-right: var(--space-small);
    }

    &--github {
      background-color: var(--github-background);

      color: var(--github-color);
    }

    &--google {
      background-color: var(--google-background);
    }
  }

  &__error {
    position: absolute;
    bottom: 0.2rem;

    color: var(--pink-500);
    font-weight: 500;
  }
}
</style>
