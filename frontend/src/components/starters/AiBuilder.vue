<template>
  <button @click.prevent="openAssistant" class="AiBuilder">
    <div class="AiBuilder__content">
      <div class="AiIcon"></div>
      <div class="AiBuilder__description">
        <h2>Builder Assistant</h2>
        <p>
          Tell the Reliably Assistant what you want to investigate, and let it
          build an experiment for you.
        </p>
      </div>
    </div>
  </button>
  <dialog
    class="AiDialog reliablyDialog reliablyDialog--transparent"
    ref="aiDialog"
  >
    <div
      class="AiDialog__content AiDialog__content--initial"
      ref="aiDialogContent"
    >
      <div class="AiDialogItem AiDialogItem--hidden">
        <div class="AiDialogItem__icon">
          <div class="AiIcon AiIcon--small"></div>
        </div>
        <div class="AiDialogItem__content">
          <p class="AiDialogItem__message">
            Welcome to the Reliably Assistant experiment builder.
          </p>
        </div>
      </div>
      <div class="AiDialogItem AiDialogItem--hidden">
        <div class="AiDialogItem__icon">
          <div class="AiIcon AiIcon--small"></div>
        </div>
        <div class="AiDialogItem__content">
          <p class="AiDialogItem__message">How can I help you?</p>
          <form class="AiDialogItem__form">
            <div class="AiDialogItem__inputWrapper">
              <textarea
                class="AiDialogItem__input"
                v-model="prompt"
                :style="`height: ${textareaHeight}px`"
                ref="input"
                data-enable-grammarly="false"
              />
              <p class="AiDialogItem__help">
                Describe an experiment idea. The more specific you are about
                your system, the more useful the results will be.<br />
                Eg. I would like to...
              </p>
            </div>
          </form>
        </div>
      </div>
      <div class="AiDialogItem" v-if="isQuestionAsked">
        <div class="AiDialogItem__icon">
          <div class="AiIcon AiIcon--small"></div>
        </div>
        <div class="AiDialogItem__content">
          <p class="AiDialogItem__message">
            Please wait while I create your experiment.
          </p>
        </div>
      </div>
    </div>
    <button class="button button--icon AiDialog__close">
      <span class="screen-reader-text">Close Assistant</span>
      <XIcon />
    </button>
  </dialog>
</template>

<script setup lang="ts">
import { ref, computed, watch } from "vue";

import XIcon from "@/components/svg/XIcon.vue";

const aiDialog = ref<HTMLDialogElement | null>(null);
const aiDialogContent = ref<HTMLElement | null>(null);

const prompt = ref<string>("");

function openAssistant() {
  if (aiDialog.value !== null) {
    aiDialog.value.showModal();

    document.body.classList.add("no-scroll");

    setTimeout(() => {
      aiDialog.value!.classList.remove("reliablyDialog--transparent");
    }, 100);

    setTimeout(() => {
      aiDialog.value!.classList.remove("aiDialog__content--hidden");
    }, 400);

    startAssistant();
  }
}

function startAssistant() {
  const items = aiDialogContent.value?.querySelectorAll(".AiDialogItem");
  if (items && items.length) {
    let index: number = 0;
    items.forEach((item) => {
      setTimeout(() => {
        item.classList.remove("AiDialogItem--hidden");
      }, index * 800);
      index++;
    });
  }
}

const isQuestionAsked = ref<boolean>(false);
const isAnswerComplete = ref<boolean>(false);
function askQuestion() {
  aiDialogContent.value?.classList.remove("Aidialog__content--initial");
}

const input = ref<HTMLElement | null>(null);
const textareaHeight = ref<number>(0);
function updateTextareaHeight() {
  // console.log();
  if (input.value) {
    input.value.style.height = "5px";
    input.value.style.height = input.value.scrollHeight + "px";
  }
}

watch(prompt, () => {
  updateTextareaHeight();
  // if (input.value) {

  // }
});
</script>

<style lang="scss">
.AiBuilder {
  position: relative;

  height: 100%;
  overflow: hidden;
  padding: 0.5rem;

  background-color: var(--pink-100);
  border: none;
  border-radius: var(--border-radius-s);
  cursor: pointer;

  text-align: left;

  &::before {
    content: "";

    position: absolute;
    top: 0;
    left: 0;
    z-index: 2;

    display: block;
    height: 100%;
    width: 100%;

    background: var(--pink-500) url("/images/assistant-button.webp") no-repeat
      top left / 100% auto;
    border-radius: var(--border-radius-s);

    transform: translate(-100%, -100%);
    transition: transform 0.3s ease-in-out;
  }

  &:hover {
    &::before {
      transform: translate(0, 0);
    }

    .AiIcon {
      animation: 10s infinite animateIcon ease-in-out;
    }
  }

  &__content {
    position: relative;
    z-index: 3;

    display: flex;
    gap: var(--space-small);
    align-items: center;
    height: 100%;
    padding: var(--space-small);

    background-color: var(--pink-100);
    border: 0.3rem solid transparent;
    border-radius: calc(var(--border-radius-s) - 0.3rem);
  }

  &__description {
    h2 {
      margin-bottom: 0.6rem;

      color: var(--pink-800);
    }

    p {
      color: var(--pink-700);
      font-size: 1.4rem;
    }
  }
}

.AiIcon {
  flex: 0 0 auto;

  height: 8rem;
  width: 8rem;

  background: var(--pink-500) url("/images/assistant-button.webp") no-repeat top
    left / 200% auto;
  border-radius: 50%;
  outline: solid 0.4rem rgba(255, 255, 255, 0.5);
  outline-offset: -0.4rem;

  &--large {
    height: 12rem;
    width: 12rem;

    outline: solid 0.6rem rgba(255, 255, 255, 0.5);
    outline-offset: -0.6rem;
  }

  &--small {
    height: 3rem;
    width: 3rem;

    outline: solid 0.2rem rgba(255, 255, 255, 0.5);
    outline-offset: -0.2rem;
  }
}

.AiDialog {
  padding: var(--space-small);

  color: var(--text-color);

  &__content {
    width: 100%;
    max-width: 80rem;
    margin-right: auto;
    margin-left: auto;

    transform: translateY(0);
    transition: transform 0.5s ease-in-out;

    &--initial {
      transform: translateY(calc(50vh - 50%));
    }

    .AiDialogItem {
      display: flex;
      gap: var(--space-small);
      margin-bottom: var(--space-large);

      opacity: 1;

      font-size: 2.4rem;

      transform: translateY(0);
      transition: all 0.3s ease-in-out 0.7s;

      &--hidden {
        opacity: 0;

        transform: translateY(10rem);
      }

      &__icon {
        padding-top: 0.3rem;
      }

      &__form {
        margin-top: var(--space-small);
      }

      &__input {
        overflow: hidden;
        padding: 0.6rem 1rem;
        min-height: 4.8rem;
        width: 100%;

        background-color: var(--grey-100);
        border: none;
        border-radius: var(--border-radius-s);
        resize: none;

        font-family: var(--body-font);
        font-size: 2.4rem;
        line-height: 1.5;
      }

      &__help {
        color: var(--text-color-dim);
        font-size: 1.6rem;
      }
    }
  }

  &__close {
    position: fixed;
    top: var(--space-small);
    right: var(--space-small);
  }
}

@keyframes animateIcon {
  0% {
    transform: rotate(0) scale(1);
  }

  2% {
    transform: rotate(360deg) scale(1);
  }

  4% {
    transform: rotate(360deg) scale(1.1);
  }

  6% {
    transform: rotate(360deg) scale(0.9);
  }

  8% {
    transform: rotate(360deg) scale(1);
  }

  100% {
    transform: rotate(360deg) scale(1);
  }
}
</style>
