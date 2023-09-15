<template>
  <li class="configurationField">
    <div class="inputWrapper">
      <label :for="`preview-${suffix}-toleranceType`">
        Tolerance type <span class="required">Required</span>
      </label>
      <select
        v-model="type"
        :id="`preview-${suffix}-toleranceType`"
        required
        @change="handleToleranceChange()"
      >
        <option v-for="t in TOLERANCE_TYPES" :key="t.value" :value="t.value">
          {{ t.label }}
        </option>
      </select>
    </div>
  </li>
  <li v-if="type === 'string'" class="configurationField">
    <div class="inputWrapper probeTolerance">
      <label :for="`preview-${suffix}-tolerance`">
        Tolerance <span class="required">Required</span>
      </label>
      <input
        type="text"
        placeholder="Enter a <string> tolerance"
        required
        v-model="toleranceString"
        @change="handleToleranceChange()"
        :id="`preview-${suffix}-tolerance`"
      />
    </div>
  </li>
  <li v-else-if="type === 'integer'">
    <div class="inputWrapper probeTolerance">
      <label :for="`preview-${suffix}-tolerance`">
        Tolerance <span class="required">Required</span>
      </label>
      <input
        type="number"
        step="1"
        placeholder="Enter an <integer> tolerance"
        required
        v-model="toleranceInteger"
        @change="handleIntegerToleranceChange()"
        :id="`preview-${suffix}-tolerance`"
      />
      <p class="inputWrapper__help">Float values will be rounded.</p>
    </div>
  </li>
  <li v-if="type === 'boolean'">
    <div class="inputWrapper">
      <label :id="`preview-${suffix}-tolerance-label`">
        Tolerance
        <span class="required">Required</span>
      </label>
      <div
        class="inputWrapper inputWrapper--tick"
        :aria-labelledby="`preview-${suffix}-tolerance-label`"
      >
        <div>
          <input
            type="radio"
            :value="true"
            v-model="toleranceBoolean"
            :id="`preview-${suffix}-tolerance-true`"
            @change="handleToleranceChange()"
          />
          <label :for="`preview-${suffix}-tolerance-true`">True</label>
        </div>
        <div>
          <input
            type="radio"
            :value="false"
            v-model="toleranceBoolean"
            :id="`preview-${suffix}-tolerance-false`"
          />
          <label :for="`preview-${suffix}-tolerance-false`">False</label>
        </div>
      </div>
    </div>
  </li>
  <li v-else-if="type === 'range'">
    <div class="inputWrapper probeTolerance probeTolerance--range">
      <div class="inputWrapper">
        <label :for="`preview-${suffix}-tolerance`">Min</label>
        <input
          type="number"
          step="1"
          v-model="toleranceRangeMin"
          @change="handleRangeToleranceChange()"
          :id="`preview-${suffix}-tolerance`"
        />
      </div>
      <div class="inputWrapper">
        <label :for="`preview-${suffix}-tolerance`">Max</label>
        <input
          type="number"
          step="1"
          v-model="toleranceRangeMax"
          @change="handleRangeToleranceChange()"
          :id="`preview-${suffix}-tolerance`"
        />
      </div>
    </div>
  </li>
  <template v-if="type === 'jsonpath'">
    <li>
      <div class="inputWrapper probeTolerance">
        <label :for="`preview-${suffix}-tolerance-jsonpath`">
          JSON Path <span class="required">Required</span>
        </label>
        <input
          type="text"
          placeholder="$.parent.list[0].key..."
          required
          v-model="toleranceJsonPath"
          @change="handleToleranceChange()"
          :id="`preview-${suffix}-tolerance-jsonpath`"
        />
      </div>
    </li>
    <li>
      <div class="inputWrapper probeTolerance">
        <label :for="`preview-${suffix}-tolerance-jsonpath-expect`">
          Expected value
        </label>
        <input
          type="text"
          placeholder=""
          v-model="toleranceJsonExpect"
          @change="handleToleranceChange()"
          :id="`preview-${suffix}-tolerance-jsonpath-expect`"
        />
        <p class="inputWrapper__help">
          Reliably will compare each value matched by the JSON Path to this
          value. If this field is left empty, the tolerance succeeds if the JSON
          Path matched at least one item.
        </p>
      </div>
    </li>
  </template>
  <template v-if="type === 'regex'">
    <li>
      <div
        class="inputWrapper probeTolerance"
        :class="{ 'inputWrapper--error': !isRegExPatternValid }"
      >
        <label :for="`preview-${suffix}-tolerance-regex-pattern`">
          RegEx pattern <span class="required">Required</span>
        </label>
        <input
          type="text"
          placeholder=""
          required
          v-model="toleranceRegExPattern"
          @change="handleToleranceChange()"
          :id="`preview-${suffix}-tolerance-regex-pattern`"
        />
        <p v-if="!isRegExPatternValid" class="inputWrapper__help">
          This doesn't seem to be a valid RegEx pattern.
        </p>
      </div>
    </li>
    <li>
      <div class="inputWrapper probeTolerance">
        <label :for="`preview-${suffix}-tolerance-regex-target`">
          RegEx target
        </label>
        <input
          type="text"
          placeholder="stdout..."
          v-model="toleranceRegExTarget"
          @change="handleToleranceChange()"
          :id="`preview-${suffix}-tolerance-regex-target`"
        />
      </div>
    </li>
  </template>
  <li v-if="type === 'probe'">
    <button class="probeSelector" @click.prevent="openToleranceProbeSelector">
      Select probe
      <ChevronDown />
    </button>
    {{ toleranceProbeId }}
    <ModalWindow
      v-if="isToleranceProbeSelectorDisplayed"
      :isUnlimited="true"
      :hasCloseButton="true"
      @close="closeToleranceProbeSelector"
    >
      <template #title>Select a tolerance probe</template>
      <template #content>
        <ActivitySelector
          to="hypothesis"
          @add-activity="addToleranceProbe"
          @close="closeToleranceProbeSelector"
        />
      </template>
    </ModalWindow>
  </li>
  <li>
    <div>Computed tolerance is of type {{ typeof tolerance }}</div>
    <div>
      {{ tolerance }}
    </div>
  </li>
</template>

<script setup lang="ts">
import { toRefs, ref, computed } from "vue";
import { useStore } from "@nanostores/vue";

import type { Probe } from "@/types/experiments";

import { template, fetchActionTemplate } from "@/stores/templates";

import JsonViewer from "@/components/_ui/JsonViewer.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import ActivitySelector from "@/components/starters/ActivitySelector.vue";
import ChevronDown from "@/components/svg/ChevronDown.vue";

const props = defineProps<{
  suffix: string;
  index: number;
}>();

const emit = defineEmits<{
  (e: "updateTolerance", index: number, value: Probe["tolerance"] | null): void;
}>();

const { suffix, index } = toRefs(props);

const type = ref<string>("string");
const toleranceString = ref<string>("");
const toleranceInteger = ref<number>(0);
const toleranceBoolean = ref<boolean>(true);
const toleranceRangeMin = ref<number>(0);
const toleranceRangeMax = ref<number>(0);
const toleranceJsonPath = ref<string>("");
const toleranceJsonExpect = ref<string>("");
const toleranceRegExPattern = ref<string>("");
const toleranceRegExTarget = ref<string>("");
const toleranceProbeId = ref<string>("");
const probeTemplate = useStore(template);

const isRegExPatternValid = computed<boolean>(() => {
  if (type.value !== "regex") {
    return true;
  } else {
    if (toleranceRegExPattern.value === "") {
      return true;
    } else {
      try {
        new RegExp(toleranceRegExPattern.value);
      } catch (e) {
        return false;
      }
      return true;
    }
  }
});

const tolerance = computed<Probe["tolerance"] | null>(() => {
  if (type.value === "string") {
    return toleranceString.value;
  } else if (type.value === "integer") {
    return toleranceInteger.value as number;
  } else if (type.value === "boolean") {
    return toleranceBoolean.value;
  } else if (type.value === "range") {
    return {
      type: "range",
      range: [toleranceRangeMin.value, toleranceRangeMax.value],
    };
  } else if (type.value === "jsonpath") {
    let t: {
      type: "jsonpath";
      path: string;
      expect?: string;
    } = {
      type: "jsonpath",
      path: toleranceJsonPath.value,
    };
    if (toleranceJsonExpect.value && toleranceJsonExpect.value !== "") {
      t.expect = toleranceJsonExpect.value;
    }
    return t;
  } else if (type.value === "regex") {
    return {
      type: "regex",
      pattern: toleranceRegExPattern.value,
    };
  } else {
    return null;
  }
});

const TOLERANCE_TYPES = ref<
  {
    label: string;
    value: string;
  }[]
>([
  { label: "String", value: "string" },
  { label: "Integer", value: "integer" },
  { label: "Range", value: "range" },
  { label: "Boolean", value: "boolean" },
  { label: "Regex", value: "regex" },
  { label: "JSON Path", value: "jsonpath" },
  { label: "Probe", value: "probe" },
]);

function handleToleranceChange() {
  console.log(
    `New tolerance for activity ${suffix.value} at index ${index.value} is ${tolerance.value}.`
  );
  emit("updateTolerance", index.value, tolerance.value);
}

function handleStringToleranceChange() {}

function handleIntegerToleranceChange() {
  if (toleranceInteger.value) {
    toleranceInteger.value = Math.round(toleranceInteger.value);
  } else {
    toleranceInteger.value = 0;
  }
  console.log("ééé");
  console.log(
    `${toleranceInteger.value} is of type ${typeof toleranceInteger.value}`
  );
  handleToleranceChange();
}

function handleRangeToleranceChange() {
  if (!toleranceRangeMin.value) {
    toleranceRangeMin.value = 0;
  }
  if (!toleranceRangeMax.value) {
    toleranceRangeMax.value = 1;
  }
  handleToleranceChange();
}

const isToleranceProbeSelectorDisplayed = ref<boolean>(false);
function openToleranceProbeSelector() {
  isToleranceProbeSelectorDisplayed.value = true;
}
function closeToleranceProbeSelector() {
  isToleranceProbeSelectorDisplayed.value = false;
}
async function addToleranceProbe(id: string, to: string) {
  console.log(id);
  toleranceProbeId.value = id;
  await fetchActionTemplate(id);
  if (probeTemplate.value) {
    const probeExperiment = JSON.parse(
      JSON.stringify(probeTemplate.value.manifest.spec.template)
    );

    if (probeExperiment["steady-state-hypothesis"] === undefined) {
      probeExperiment["steady-state-hypothesis"] = {
        title: "Steady-State Hypothesis",
        probes: [],
      };
    }
    if (probeExperiment.method === undefined) {
      probeExperiment.method = [];
    }
    if (probeExperiment.rollbacks === undefined) {
      probeExperiment.rollbacks = [];
    }

    let probeType = "method";
    if (probeExperiment.method!.length === 0) {
      if (probeExperiment["steady-state-hypothesis"].probes!.length) {
        probeType = "hypothesis";
      } else if (probeExperiment.rollbacks.length) {
        probeType = "rollbacks";
      }
    }

    // Now create the form
  }
}
</script>

<style lang="scss">
.probeTolerance {
  &--range {
    display: flex;
    gap: var(--space-small);

    > div.inputWrapper {
      margin-top: 0 !important;
    }
  }
}

.probeSelector {
  all: unset;

  position: relative;

  box-sizing: border-box;
  display: block;
  width: 100%;
  padding: 0.5em;

  background-color: var(--form-input-background);
  border: 0.1rem solid var(--form-input-border);
  border-radius: var(--border-radius-m);

  color: var(--text-color);
  font-family: var(--body-font);
  font-size: 1.6rem;

  &:focus {
    outline: 2px solid var(--form-input-focus);
  }

  svg {
    position: absolute;
    top: 50%;
    right: 0.4rem;

    height: 1.2rem;

    transform: translateY(-50%);
  }
}
</style>
