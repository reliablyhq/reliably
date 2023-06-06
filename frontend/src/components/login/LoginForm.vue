<template>
  <section v-if="join" class="loginMessage">
    You've been invited to join an organization on Reliably
  </section>
  <section class="login" :class="{ 'login--error': hasLoginFailed }">
    <ReliablyLogo class="logo" />
    <div v-if="mode === 'mail'">
      <EmailLogin />
    </div>
    <div v-else-if="mode === 'oauth'">
      <div
        class="login__links"
        :class="{ 'login__links--disabled': !acceptTOS }"
      >
        <a
          v-if="providers && providers.includes('github')"
          :href="loginWithGitHubUrl"
          class="loginButton loginButton--github button"
        >
          <GithubLogo />
          {{ actionVerb }} with GitHub
        </a>
        <a
          v-if="providers && providers.includes('google')"
          :href="loginWithGoogleUrl"
          class="loginButton loginButton--google button"
        >
          <GoogleG />
          {{ actionVerb }} with Google
        </a>
      </div>
      <form class="form">
        <div class="inputWrapper inputWrapper--tick">
          <div>
            <input
              type="checkbox"
              v-model="acceptTOS"
              id="acceptTOS"
              name="acceptTOS"
            />
            <label for="acceptTOS">
              I accept Reliably's
              <a
                href="https://reliably.com/legal/"
                target="_blank"
                rel="noopener noreferer"
              >
                Terms of Service
              </a>
            </label>
          </div>
        </div>
      </form>
    </div>
    <p v-if="hasLoginFailed" class="login__error">
      We couldn't log you in. Please try again.
    </p>
  </section>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, onMounted } from "vue";

import EmailLogin from "@/components/login/EmailLogin.vue";
import GithubLogo from "@/components/svg/GithubLogo.vue";
import GoogleG from "@/components/svg/GoogleG.vue";
import ReliablyLogo from "@/components/svg/ReliablyLogo.vue";

const props = defineProps<{
  register?: boolean;
  join?: boolean;
  mode?: string;
  providers?: string[];
}>();
const { register, join, mode, providers } = toRefs(props);

const acceptTOS = ref<boolean>(false);

const loginWithGitHubUrl = computed<string>(() => {
  return acceptTOS.value ? `/login/with/github${params.value}` : "";
});

const loginWithGoogleUrl = computed<string>(() => {
  return acceptTOS.value ? `/login/with/google${params.value}` : "";
});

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

const params = ref<string>("");
function getRedirectParameters() {
  let location = window.location;
  let p = new URLSearchParams(location.search);
  if (
    p.has("redirect_to") &&
    p.get("redirect_to") === "subscribe" &&
    p.has("plan")
  ) {
    params.value = `?redirect_to=subscribe&plan=${p.get("plan")}`;
  }
}

function getInviteParameters() {
  if (join !== undefined && join.value === true) {
    let location = window.location;
    let p = new URLSearchParams(location.search);
    if (p.has("invite")) {
      params.value = `?join=${p.get("invite")}`;
      if (localStorage.getItem("reliably:context")) {
        const u = localStorage.getItem("reliably:user");
        if (u !== null) {
          const user = JSON.parse(u);
          const picture = user.profile.picture;
          if (picture.startsWith("https://avatars.githubusercontent.com")) {
            location.replace(`/login/with/github${params.value}`);
          } else if (picture.startsWith("https://lh3.googleusercontent.com")) {
            location.replace(`/login/with/google${params.value}`);
          }
        }
      }
    } else {
      location.replace("/login/");
    }
  }
}

const actionVerb = computed<string>(() => {
  if (register !== undefined && register.value === true) {
    return "Register";
  } else if (join !== undefined && join.value === true) {
    return "Join";
  } else {
    return "Log in";
  }
});

onMounted(() => {
  getLoginStatus();
  getRedirectParameters();
  if (join !== undefined && join.value === true) {
    getInviteParameters();
  }
});
</script>

<style lang="scss" scoped>
.loginMessage {
  margin-bottom: var(--space-medium);
  max-width: 80rem;

  color: var(--text-color-bright);
  font-size: 3rem;
  font-weight: 700;
  text-align: center;
}

.login {
  position: relative;

  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-medium);
  margin-bottom: var(--space-small);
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

  &__links {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--space-medium);

    &--disabled {
      cursor: not-allowed;
    }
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

    &[href=""] {
      opacity: 0.5;
      pointer-events: none;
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
