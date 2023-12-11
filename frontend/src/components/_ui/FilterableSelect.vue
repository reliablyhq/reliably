<template>
  <div class="filterableSelect">
    <label :for="`listbox-${id}`" :id="`label-${id}`">
      {{ label }} <span v-if="isRequired" class="required">Required</span>
    </label>
    <div class="filterableSelect__wrapper">
      <input
        v-if="isListDisplayed"
        class="filterableSelect__filter"
        v-model="optionFilter"
        placeholder="Type to filter"
        ref="filter"
      />
      <div
        v-else
        :aria-controls="`select-${id}`"
        aria-expanded="false"
        aria-haspop="listbox"
        class="filterableSelect__chosen"
        @click.prevent="displayList"
      >
        {{ chosenText }}
      </div>
      <ul
        role="listbox"
        :aria-labelledby="`label-${id}`"
        :id="`listbox-${id}`"
        class="list-reset"
        :class="listClass"
        ref="list"
        @change="emitUpdate"
      >
        <li
          role="option"
          aria-selected="false"
          v-for="opt in filteredOptions"
          :key="opt.val"
          :value="opt.val"
          @click.prevent="setValue(opt)"
        >
          {{ opt.label }}
        </li>
      </ul>
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, computed, onMounted, nextTick } from "vue";
import { onClickOutside } from "@vueuse/core";
import { v4 as uuid } from "uuid";

import type { FilterableSelectOption } from "@/types/ui-types";

const props = defineProps<{
  modelValue: string | null;
  label: string;
  options: FilterableSelectOption[];
  isRequired?: boolean;
}>();

const { label, options, modelValue } = toRefs(props);

const emit = defineEmits<{
  (e: "update:modelValue", value: string | null): void;
}>();

function emitUpdate() {
  emit("update:modelValue", chosenVal.value);
}

const id = ref<string>("");
const filter = ref<HTMLElement | null>(null);
const list = ref<HTMLElement | null>(null);

const isListDisplayed = ref<boolean>(false);
const optionFilter = ref<string>("");
const chosenText = ref<string>("Select a deployment");
const chosenVal = ref<string>("");

const filteredOptions = computed<FilterableSelectOption[]>(() => {
  return options.value.filter((opt) => {
    return opt.label.toLowerCase().match(optionFilter.value.toLowerCase());
  });
});

function displayList() {
  isListDisplayed.value = true;
  nextTick(() => {
    filter.value!.focus();
  });
}

function hideList() {
  isListDisplayed.value = false;
}

const listClass = computed<string>(() => {
  if (isListDisplayed.value) {
    return "filterableSelect__list filterableSelect__list--visible";
  } else {
    return "filterableSelect__list";
  }
});

function setValue(opt: FilterableSelectOption) {
  console.log(opt.val);
  chosenText.value = opt.label;
  chosenVal.value = opt.val;
  emitUpdate();
  hideList();
}

onClickOutside(list, () => {
  hideList();
});

onMounted(() => {
  id.value = uuid();
  // chosenText.value = label.value;
});
</script>

<style lang="scss" scoped>
.filterableSelect {
  &__wrapper {
    position: relative;
  }

  &__list {
    position: absolute;
    top: calc(100% + 0.3rem);
    left: 0;
    z-index: 99;

    display: none;
    max-height: calc(100vh - 6rem);
    overflow-y: auto;
    width: 100%;

    background-color: var(--form-input-background);
    border: 0.1rem solid var(--form-input-border);
    border-radius: var(--border-radius-m);
    box-shadow: 0 0.3em 0.9em rgba(0, 0, 0, 0.2);

    &--visible {
      display: block;
    }

    li {
      margin-bottom: 0;
      padding: 0.6rem;

      cursor: default;

      &:hover {
        background-color: var(--pink-100);
      }
    }
  }

  &__chosen {
    display: block;
    width: 100%;
    padding: 0.5em;
    background-color: var(--form-input-background);
    border: 0.1rem solid var(--form-input-border);
    border-radius: var(--border-radius-m);
    color: var(--text-color);
    font-family: var(--body-font);
    font-size: 1.6rem;
  }
}
</style>
