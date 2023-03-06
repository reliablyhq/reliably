<template>
  <section class="login" :class="{ 'login--error': hasLoginFailed }">
    <ReliablyLogo class="logo" />
    <a
      :href="`/login/with/github${redirect}`"
      class="loginButton loginButton--github button"
    >
      <GithubLogo />
      {{ actionVerb }} with GitHub
    </a>
    <a
      :href="`/login/with/google${redirect}`"
      class="loginButton loginButton--google button"
    >
      <GoogleG />
      {{ actionVerb }} with Google
    </a>
    <p v-if="hasLoginFailed" class="login__error">
      We couldn't log you in. Please try again.
    </p>
  </section>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, onMounted } from "vue";

import GithubLogo from "@/components/svg/GithubLogo.vue";
import GoogleG from "@/components/svg/GoogleG.vue";
import ReliablyLogo from "@/components/svg/ReliablyLogo.vue";

const props = defineProps<{
  register?: boolean;
}>();
const { register } = toRefs(props);

const hasLoginFailed = ref(false);
const getLoginStatus = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("s")) {
    if (params.get("s") === "failed") {
      hasLoginFailed.value = true;
    }
  }
};

const redirect = ref<string>("");
function getRedirectParameters() {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (
    params.has("redirect_to") &&
    params.get("redirect_to") === "subscribe" &&
    params.has("plan")
  ) {
    redirect.value = `?redirect_to=subscribe&plan=${params.get("plan")}`;
  }
}

const actionVerb = computed<string>(() => {
  if (register !== undefined && register.value === true) {
    return "Register";
  } else {
    return "Log in";
  }
});

onMounted(() => {
  getLoginStatus();
  getRedirectParameters();
});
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

      color: var(--text-color);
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
