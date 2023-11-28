<template>
  <div class="AiBuilder">
    <div class="AiBuilder__content">
      <div class="AiBuilder__icon"></div>
      <div class="AiBuilder__description">
        <h2>Builder Assistant</h2>
        <p>
          Tell the Reliably Assistant what you want to investigate, and let it
          build an experiment for you.
        </p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts"></script>

<style lang="scss">
.AiBuilder {
  position: relative;

  height: 100%;
  overflow: hidden;
  padding: 0.5rem;

  background-color: var(--section-background);
  border-radius: var(--border-radius-s);
  cursor: pointer;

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

    .AiBuilder__icon {
      animation: 10s infinite assistantButton ease-in-out;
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

    background-color: var(--section-background);
    border: 0.3rem solid transparent;
    border-radius: calc(var(--border-radius-s) - 0.3rem);
  }

  &__icon {
    flex: 0 0 auto;

    height: 8rem;
    width: 8rem;

    background: var(--pink-500) url("/images/assistant-button.webp") no-repeat
      top left / 200% auto;
    border-radius: 50%;
    outline: solid 0.4rem rgba(255, 255, 255, 0.5);
    outline-offset: -0.4rem;
  }

  &__description {
    h2 {
      margin-bottom: 0.6rem;

      color: var(--pink-800);
    }

    p {
      color: var(--text-color-dim);
      font-size: 1.4rem;
    }
  }
}

@keyframes assistantButton {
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
