<template>
  <div class="reliablyLoader">
    <ReliablyAnimated />
  </div>
</template>

<script setup lang="ts">
import ReliablyAnimated from "@/components/svg/ReliablyAnimated.vue";
</script>

<style lang="scss" scoped>
.reliablyLoader {
  display: flex;
  align-items: center;
  justify-content: center;
  height: calc(100% - var(--space-medium));
  width: 100%;

  svg {
    height: 7.2rem;
  }
}
</style>
