<template></template>

<script setup lang="ts">
import { onMounted } from "vue";

import { addNotification } from "@/stores/notifications";
import type { Notification } from "@/types/ui-types";

function handle403Redirect() {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("origin") && params.get("origin") === "403") {
    let orgName = params.get("org_name");
    const n: Notification = {
      title: `You are not a member of organization ${orgName} anymore`,
      message:
        "If you think this is an error, please contact a member of the organization.",
      type: "warning",
    };
    addNotification(n);
  }
}

onMounted(() => {
  handle403Redirect();
});
</script>
