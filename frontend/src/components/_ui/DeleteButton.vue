<template>
  <button
    class="deleteButton button button--iconDanger hasTooltip hasTooltip--bottom-center"
    aria-label="Delete"
    label="Delete"
  >
    <TrashIcon />
  </button>
</template>

<script setup lang="ts">
import TrashIcon from "@/components/svg/TrashIcon.vue";
</script>
