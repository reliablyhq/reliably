<template>
  <LoadingPlaceholder v-if="isLoading" />
  <div v-else class="tokensLists">
    <div v-for="(org, index) in t" :key="index">
      <h2>{{ org.org.name }}</h2>
      <ul v-if="org.tokens.length > 0" class="tokensList tableList">
        <li class="tableList__row tableList__row--header">
          <div class="tableList__cell">Name</div>
          <div class="tableList__cell">Value</div>
          <div class="tableList__cell">Date</div>
        </li>
        <TokenPreview v-for="t in org.tokens" :key="t.id" :t="t" />
      </ul>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import type { TokensApiResponse, Token } from "@/types/user";

import { tokens, fetchTokens } from "@/stores/user";

// import TokenPreview from "@/components/deployments/TokenPreview.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import TokenPreview from "./TokenPreview.vue";

const isLoading = ref(true);
const t = ref<TokensApiResponse[]>([]);

const getTokens = async () => {
  await fetchTokens();
  t.value = tokens.get();
};

onMounted(async () => {
  isLoading.value = true;
  await getTokens();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped></style>
