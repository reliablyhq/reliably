<template></template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { useStore } from "@nanostores/vue";
import { isLoggedIn, organizationToken, tryLogin } from "@/stores/user";

const isUserLoggedIn = useStore(isLoggedIn);
const userToken = useStore(organizationToken);

const context = ref<string | undefined>(undefined);

const getContext = () => {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("context")) {
    context.value = params.get("context")!;
  }
};

const loginSubmitHandler = async () => {
  if (context.value !== undefined) {
    await tryLogin(context.value);
    if (isUserLoggedIn && userToken.value) {
      let location = window.location;
      let params = new URLSearchParams(location.search);
      if (params.has("redirect_to")) {
        const redirect = params.get("redirect_to")!;
        if (redirect === "subscribe") {
          const plan = params.get("plan");
          location.replace(`/settings/billing/?plan=${plan}`);
        }
      } else {
        location.replace("/");
      }
    } else {
      location.replace("/login?s=failed");
    }
  }
};

onMounted(async () => {
  await getContext();
  await loginSubmitHandler();
});
</script>
