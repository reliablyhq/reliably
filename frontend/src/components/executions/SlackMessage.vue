<template>
  <div class="timelineSlackMessage">
    <div v-if="message.bot_profile" class="author">
      <img
        :src="message.bot_profile.icons.image_72"
        alt=""
        class="author__icon"
      />
      <span class="author__info">
        <span class="author__name">{{ message.bot_profile.name }}</span> in
        <span class="author__channel">{{ channel }}</span>
      </span>
    </div>
    <div v-if="message.blocks" class="blocks">
      <div
        class="blocks__block"
        v-for="(b, index) in message.blocks"
        :key="index"
      >
        <div v-for="(e, index2) in b.elements" :key="index2">
          <p v-if="e.text">{{ e.text }}</p>
          <div v-else-if="e.elements">
            <div v-for="(el, index3) in e.elements" :key="index3">
              <p v-if="el.text">{{ el.text }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
    <div v-if="message.attachments" class="attachments">
      <div
        v-for="(a, index) in message.attachments"
        class="attachments__item"
        :key="index"
      >
        <div v-if="a.fields" class="attachments__fields">
          <div
            v-for="(field, index2) in a.fields"
            class="field"
            :class="{ 'field--short': field.short }"
            :key="index2"
          >
            <div class="field__title">{{ field.title }}</div>
            <div class="field__value">{{ field.value }}</div>
          </div>
        </div>
        <div v-else-if="a.blocks" class="attachments__blocks">
          <div v-for="(block, index2) in a.blocks" class="block" :key="index2">
            <div v-if="block.text">
              <p
                class="block__text"
                :class="{
                  'block__text--markdown': block.text.type === 'mrkdwn',
                }"
              >
                {{ block.text.text }}
              </p>
            </div>
            <div v-else-if="block.elements">
              <div v-for="(el, index3) in block.elements" :key="index3">
                <p
                  class="block__text"
                  :class="{
                    'block__text--markdown': el.type === 'mrkdwn',
                  }"
                >
                  {{ el.text }}
                </p>
              </div>
            </div>
          </div>
        </div>
        <div v-else class="attachments__fallback">
          {{ a.fallback }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { toRefs } from "vue";
import type { SlackMessage } from "@/types/executions";

const props = defineProps<{
  message: SlackMessage;
  channel: string;
}>();
const { message, channel } = toRefs(props);
</script>
