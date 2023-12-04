<template>
  <form
    class="scenarioParameter"
    :class="{ 'scenarioParameter--inactive': !isActive }"
    @click.prevent="reactivate"
    @keyup.enter.prevent="submitParameter"
  >
    <div class="scenarioParameter__inputWrapper">
      <label
        class="scenarioParameterLabel"
        :for="`scenarioParameterInput-${itemIndex}-${paramIndex}`"
      >
        <span class="scenarioParameterLabel__title">{{
          parameter.parameter.title
        }}</span>
        for
        <span
          :class="`scenarioParameterLabel__type scenarioParameterLabel__type--${parameter.item_type}`"
          >{{ parameter.item_type }}</span
        >&nbsp;
        <span
          class="scenarioParameterLabel__item"
          v-html="breakableName(parameter.item_name)"
        ></span>
      </label>
      <div class="promptWrapper">
        <textarea
          class="scenarioParameter__input"
          :name="`scenarioParameterInput-${itemIndex}-${paramIndex}`"
          v-model="value"
          :style="`height: ${textareaHeight}px`"
          ref="input"
          data-enable-grammarly="false"
          @keydown.enter.prevent
        />
        <button
          class="promptButton"
          @click.prevent="submitParameter"
          ref="questionButton"
        >
          ↵
          <span class="screen-reader-text">Submit question</span>
        </button>
      </div>
      <p
        v-if="isActive && history && history.length"
        class="AiDialogItem__help"
      >
        Values used for similarly named parameters:
        <button
          v-for="item in history"
          :key="item"
          @click.prevent="setValue(item)"
          class="scenarioParameter__historyItem"
        >
          {{ item }}
        </button>
      </p>
      <p class="AiDialogItem__help">
        Expected parameter type: {{ parameter.parameter.type }}
      </p>
    </div>
  </form>
</template>

<script setup lang="ts">
import { toRefs, ref, watch, onMounted } from "vue";

import type { UiScenarioParameter } from "@/types/scenarios";

import { breakableName } from "@/utils/strings";

const props = defineProps<{
  parameter: UiScenarioParameter;
  itemIndex: number;
  paramIndex: number;
  history?: string[] | null | undefined;
}>();

const { parameter, itemIndex, paramIndex, history } = toRefs(props);

const emit = defineEmits<{
  (
    e: "update-parameter",
    value: string,
    key: string,
    itemIndex: number,
    paramIndex: number,
    reactivated?: boolean
  ): void;
}>();

const isActive = ref<boolean>(false);
const wasReactivated = ref<boolean>(false);
const value = ref<string>("");

function setValue(v: string) {
  value.value = v;
  input.value?.focus();
}

function submitParameter() {
  console.log("[ScenarioParameter.vue] submit");
  if (wasReactivated.value) {
    emit(
      "update-parameter",
      value.value,
      parameter.value.parameter.key,
      itemIndex.value,
      paramIndex.value,
      true
    );
  } else {
    console.log("[ScenarioParameter.vue] emitting with values");
    console.log(value.value);
    console.log(parameter.value.parameter.key);
    console.log(itemIndex.value);
    console.log(paramIndex.value);
    emit(
      "update-parameter",
      value.value,
      parameter.value.parameter.key,
      itemIndex.value,
      paramIndex.value
    );
    console.log("emit done");
  }
  input.value!.setAttribute("disabled", "");
  isActive.value = false;
}

function reactivate() {
  if (!isActive.value) {
    isActive.value = true;
    wasReactivated.value = true;
    input.value!.removeAttribute("disabled");
  }
}

// Utils
const input = ref<HTMLElement | null>(null);
const textareaHeight = ref<number>(0);
function updateTextareaHeight() {
  if (input.value) {
    input.value.style.height = "5px";
    input.value.style.height = input.value.scrollHeight + "px";
  }
}

watch(value, () => {
  updateTextareaHeight();
});

onMounted(() => {
  console.log("ScenarioParameter.vue mounted");
  isActive.value = true;
  input.value?.focus();
});
</script>

<style lang="scss" scoped>
.scenarioParameter {
  position: relative;

  &--inactive {
    cursor: pointer;
    opacity: 0.5;

    * {
      pointer-events: none;
    }

    &:hover {
      opacity: 1;
    }
  }

  .scenarioParameterLabel {
    color: var(--text-color-dim);

    &__title {
      color: var(--text-color);
    }

    &__type {
      padding: 0.1rem 0.3rem;

      background-color: var(--grey-200);
      border-radius: var(--border-radius-s);

      font-size: 1.8rem;
      font-weight: 700;
      text-transform: uppercase;

      &--action {
        background-color: var(--pink-100);

        color: var(--pink-500);
      }

      &--probe {
        background-color: var(--green-100);

        color: var(--green-500);
      }
    }

    &__item {
      color: var(--inline-code-color);
      font-family: monospace;
      font-size: 2rem;
      font-weight: 700;
    }
  }

  .promptWrapper {
    position: relative;
  }

  .promptButton {
    all: unset;

    position: absolute;
    right: 0.6rem;
    bottom: 1.1rem;

    display: block;
    height: 2.4rem;
    width: 2.4rem;
    padding: 0.6rem 0.6rem 0.3rem;

    border: 0.1rem solid var(--grey-400);
    border-radius: var(--border-radius-s);
    background-color: var(--grey-200);
    cursor: pointer;

    color: var(--text-color);
    font-size: 1.6rem;
    text-align: center;

    &:hover {
      background-color: var(--green-400);
      border-color: var(--green-500);

      color: var(--green-900);
    }

    &--hidden {
      position: absolute;

      height: 0;
      width: 0;

      opacity: 0;
    }

    &:focus {
      outline: 0.2rem solid red;
    }
  }

  &__input {
    overflow: hidden;
    padding: 0.6rem 1rem;
    min-height: 4.8rem;
    width: 100%;

    background-color: var(--grey-100);
    border: 0.1rem solid var(--grey-400);
    border-radius: var(--border-radius-s);
    resize: none;

    font-family: var(--body-font);
    font-size: 2.4rem;
    line-height: 1.5;
  }

  &__historyItem {
    all: unset;

    cursor: pointer;

    color: var(--blue-500);

    &:hover {
      text-decoration: underline;
    }

    &:not(:last-child) {
      &::after {
        content: ", ";

        display: inline-block;

        color: var(--text-color-dim);
        text-decoration: none !important;
        white-space: pre;
      }
    }
  }
}
</style>
