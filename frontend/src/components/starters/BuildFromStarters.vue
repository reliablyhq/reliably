<template>
  <LoadingPlaceholder size="large" v-if="isLoading" />
  <article
    class="buildFromStarters"
    v-else-if="temp !== undefined && temp !== null && temp.id !== undefined"
  >
    <header class="pageHeader">
      <div v-if="!editTitle">
        <h1 class="pageHeader__title">
          {{ experiment!.title }}
        </h1>
        <button
          class="button button--creative button--small"
          @click.prevent="toggleEditTitle"
        >
          Edit experiment title
        </button>
      </div>
      <div v-else>
        <div class="inputWrapper inputWrapper--wide">
          <input type="text" id="experimentTitle" v-model="experimentTitle" />
          <label for="experimentTitle" class="screen-reader-text">
            Edit experiment title
          </label>
          <button
            class="button button--creative button--small"
            @click.prevent="saveTitle"
          >
            Save
          </button>
          <button
            class="button button--ghost button--small"
            @click.prevent="toggleEditTitle"
          >
            Cancel
          </button>
        </div>
      </div>
    </header>
    <p class="buildFromStarters__intro">
      Add one or more activities and fill the form with the requested
      information, to create a new experiment. You can then run it wherever you
      want: on your own system, with a Reliably Deployment, or in the Reliably
      Cloud.
    </p>
    <div class="buildFromStarters__meta">
      <div class="buildFromStarters__description">
        <h2>Description</h2>
        <div v-if="!editDescription">
          <p>{{ temp.manifest.spec.template.description }}</p>
          <button
            class="button button--creative button--small"
            @click.prevent="toggleEditDescription"
          >
            Edit description
          </button>
        </div>
        <form v-else class="form">
          <div class="inputWrapper inputWrapper--wide">
            <textarea
              id="experimentDescription"
              v-model="experimentDescription"
            />
            <label for="experimentDescription" class="screen-reader-text">
              Edit experiment description
            </label>
            <button
              class="button button--creative button--small"
              @click.prevent="saveDescription"
            >
              Save
            </button>
            <button
              class="button button--ghost button--small"
              @click.prevent="toggleEditDescription"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
      <div class="buildFromStarters__tags">
        <h2>Tags</h2>
        <form class="form">
          <ExperimentTags v-model="tags" :hideLabel="true" />
        </form>
      </div>
      <div class="buildFromStarters__contributions">
        <h2>Contributions</h2>
        <form class="form">
          <ExperimentContributions v-model="contributions" :hideLabel="true" />
        </form>
      </div>
    </div>
    <div class="buildFromStarters__form">
      <div>
        <section class="experimentWorkflow">
          <div ref="warmupWrapper">
            <h3>
              Warm up
              <span
                class="hasTooltip hasTooltip--center-right"
                aria-label="Prepare your system for the experiment turbulence. While this phase is optional, people like to use it to inject traffic, set up some resources, or any other action or probe you want to run before turbulence."
              >
                <HelpCircle />
              </span>
            </h3>
            <div class="experimentStreamWrapper">
              <div class="experimentStreamActions">
                <AssistantButton
                  v-if="possibleRelated.warmup.length"
                  :count="possibleRelated.warmup.length"
                  @click.prevent="handleRelatedAssistant('warmup')"
                />
              </div>
              <div class="experimentStream">
                <div
                  v-if="fullModeTemplate.warmup.length === 0"
                  class="activityWrapper"
                >
                  <button
                    @click.prevent="addActivity('warmup', 'before', 0)"
                    class="activitySettings activitySettings--empty"
                  >
                    Your warm up section is currently empty.<br />
                    <span>Add probes and actions</span>
                  </button>
                </div>
                <draggable
                  class="experimentStream__draggable"
                  :list="fullModeTemplate.warmup"
                  group="activities"
                  item-key="name"
                  @change="handleDragEvent($event, 'warmup')"
                >
                  <template #item="{ element, index }">
                    <div class="activityWrapper">
                      <details
                        :ref="addActivityRef"
                        class="activitySettings"
                        open
                      >
                        <summary class="activitySettings__header">
                          <ActivityFormStatus :array="element.fieldsStatus" />
                          <ActivityHeader
                            :activity="getActivityMeta(element)"
                          />
                          <span class="activitySettings__chevron"
                            ><ChevronDown
                          /></span>
                          <button
                            v-if="index === 0"
                            class="activitySettings__add activitySettings__add--before hasTooltip hasTooltip--top-center"
                            label="Add before"
                            aria-label="Add before"
                            @click.prevent="
                              addActivity('warmup', 'before', index)
                            "
                          >
                            <PlusIcon />
                            <span class="screen-reader-text">Add before</span>
                          </button>
                          <button
                            class="activitySettings__add activitySettings__add--after hasTooltip hasTooltip--top-center"
                            label="Add after"
                            aria-label="Add after"
                            @click.prevent="
                              addActivity('warmup', 'after', index)
                            "
                          >
                            <PlusIcon />
                            <span class="screen-reader-text">Add after</span>
                          </button>
                          <button
                            class="activitySettings__remove button button--icon hasTooltip hasTooltip--bottom-center"
                            label="Remove activity"
                            aria-label="Remove activity"
                            @click.prevent="removeActivity('warmup', index)"
                          >
                            <TrashIcon />
                          </button>
                          <ActivityLink
                            :index="index"
                            :total="fullModeTemplate.warmup.length"
                          />
                        </summary>
                        <form class="form">
                          <ul class="configurationFields list-reset">
                            <li
                              v-for="(field, fieldIndex) in element.template
                                .manifest.spec.schema.configuration"
                              class="configurationField"
                              :key="`m-${element.suffix}-${fieldIndex}`"
                            >
                              <CreateExperimentField
                                :configuration="field"
                                :index="fieldIndex"
                                :suffix="element.suffix"
                                @update-configuration="
                                  updateFullModeConfiguration
                                "
                              />
                            </li>
                            <li
                              v-if="
                                temp.manifest.spec.schema.configuration
                                  .length === 0
                              "
                            >
                              <strong>
                                This activity doesn't require any configuration.
                              </strong>
                            </li>
                            <li class="configurationField">
                              <div class="inputWrapper inputWrapper--tick">
                                <div>
                                  <input
                                    type="checkbox"
                                    value="true"
                                    v-model="
                                      fullModeTemplate.warmup[index].background
                                    "
                                    @change="
                                      handleBackgroundChange('warmup', index)
                                    "
                                    :id="`preview-${element.suffix}-background`"
                                  />
                                  <label
                                    :for="`preview-${element.suffix}-background`"
                                  >
                                    Run in the background
                                  </label>
                                </div>
                              </div>
                            </li>
                          </ul>
                        </form>
                      </details>
                    </div>
                  </template>
                </draggable>
              </div>
            </div>
            <ActivityStreamLink :first="true" />
          </div>
          <div ref="methodWrapper">
            <h3>
              Turbulence
              <span
                class="hasTooltip hasTooltip--center-right"
                aria-label="Turbulence is the core of your experiments. Use actions to interact with your system and probes to measure the result."
              >
                <HelpCircle />
              </span>
            </h3>
            <div class="experimentStreamWrapper">
              <div class="experimentStreamActions">
                <AssistantButton
                  v-if="possibleRelated.method.length"
                  :count="possibleRelated.method.length"
                  @click.prevent="handleRelatedAssistant('method')"
                />
              </div>
              <div class="experimentStream">
                <div
                  v-if="fullModeTemplate.method.length === 0"
                  class="activityWrapper"
                >
                  <button
                    @click.prevent="addActivity('method', 'before', 0)"
                    class="activitySettings activitySettings--empty"
                  >
                    Your turbulence section is currently empty.<br />
                    <span>Add probes and actions</span>
                  </button>
                </div>
                <draggable
                  class="experimentStream__draggable"
                  :list="fullModeTemplate.method"
                  group="activities"
                  item-key="name"
                  @change="handleDragEvent($event, 'method')"
                >
                  <template #item="{ element, index }">
                    <div class="activityWrapper">
                      <details
                        :ref="addActivityRef"
                        class="activitySettings"
                        open
                      >
                        <summary class="activitySettings__header">
                          <ActivityFormStatus :array="element.fieldsStatus" />
                          <ActivityHeader
                            :activity="getActivityMeta(element)"
                          />
                          <span class="activitySettings__chevron"
                            ><ChevronDown
                          /></span>
                          <button
                            v-if="index === 0"
                            class="activitySettings__add activitySettings__add--before hasTooltip hasTooltip--top-center"
                            label="Add before"
                            aria-label="Add before"
                            @click.prevent="
                              addActivity('method', 'before', index)
                            "
                          >
                            <PlusIcon />
                            <span class="screen-reader-text">Add before</span>
                          </button>
                          <button
                            class="activitySettings__add activitySettings__add--after hasTooltip hasTooltip--top-center"
                            label="Add after"
                            aria-label="Add after"
                            @click.prevent="
                              addActivity('method', 'after', index)
                            "
                          >
                            <PlusIcon />
                            <span class="screen-reader-text">Add after</span>
                          </button>
                          <button
                            class="activitySettings__remove button button--icon hasTooltip hasTooltip--bottom-center"
                            label="Remove activity"
                            aria-label="Remove activity"
                            @click.prevent="removeActivity('method', index)"
                          >
                            <TrashIcon />
                          </button>
                          <ActivityLink
                            :index="index"
                            :total="fullModeTemplate.method.length"
                          />
                        </summary>
                        <form class="form">
                          <ul class="configurationFields list-reset">
                            <li
                              v-for="(field, fieldIndex) in element.template
                                .manifest.spec.schema.configuration"
                              class="configurationField"
                              :key="`m-${element.suffix}-${fieldIndex}`"
                            >
                              <CreateExperimentField
                                :configuration="field"
                                :index="fieldIndex"
                                :suffix="element.suffix"
                                @update-configuration="
                                  updateFullModeConfiguration
                                "
                              />
                            </li>
                            <li
                              v-if="
                                temp.manifest.spec.schema.configuration
                                  .length === 0
                              "
                            >
                              <strong>
                                This activity doesn't require any configuration.
                              </strong>
                            </li>
                            <li class="configurationField">
                              <div class="inputWrapper inputWrapper--tick">
                                <div>
                                  <input
                                    type="checkbox"
                                    value="true"
                                    v-model="
                                      fullModeTemplate.method[index].background
                                    "
                                    @change="
                                      handleBackgroundChange('method', index)
                                    "
                                    :id="`preview-${element.suffix}-background`"
                                  />
                                  <label
                                    :for="`preview-${element.suffix}-background`"
                                  >
                                    Run in the background
                                  </label>
                                </div>
                              </div>
                            </li>
                          </ul>
                        </form>
                      </details>
                    </div>
                  </template>
                </draggable>
                <!-- <div
                  v-for="(activity, index) in fullModeTemplate.method"
                  class="activityWrapper"
                  :key="`m-${index}`"
                >
                  <details ref="everyForm" class="activitySettings" open>
                    <summary class="activitySettings__header">
                      <ActivityFormStatus :array="activity.fieldsStatus" />
                      <ActivityHeader :activity="getActivityMeta(activity)" />
                      <span class="activitySettings__chevron"
                        ><ChevronDown
                      /></span>
                      <button
                        v-if="index === 0"
                        class="activitySettings__add activitySettings__add--before hasTooltip hasTooltip--top-center"
                        label="Add before"
                        aria-label="Add before"
                        @click.prevent="addActivity('method', 'before', index)"
                      >
                        <PlusIcon />
                        <span class="screen-reader-text">Add before</span>
                      </button>
                      <button
                        class="activitySettings__add activitySettings__add--after hasTooltip hasTooltip--top-center"
                        label="Add after"
                        aria-label="Add after"
                        @click.prevent="addActivity('method', 'after', index)"
                      >
                        <PlusIcon />
                        <span class="screen-reader-text">Add after</span>
                      </button>
                      <button
                        class="activitySettings__remove button button--icon hasTooltip hasTooltip--bottom-center"
                        label="Remove activity"
                        aria-label="Remove activity"
                        @click.prevent="removeActivity('method', index)"
                      >
                        <TrashIcon />
                      </button>
                      <ActivityLink
                        :index="index"
                        :total="fullModeTemplate.method.length"
                      />
                    </summary>
                    <form class="form">
                      <ul class="configurationFields list-reset">
                        <li
                          v-for="(field, fieldIndex) in activity.template
                            .manifest.spec.schema.configuration"
                          class="configurationField"
                          :key="`m-${activity.suffix}-${fieldIndex}`"
                        >
                          <CreateExperimentField
                            :configuration="field"
                            :index="fieldIndex"
                            :suffix="activity.suffix"
                            @update-configuration="updateFullModeConfiguration"
                          />
                        </li>
                        <li
                          v-if="
                            temp.manifest.spec.schema.configuration.length === 0
                          "
                        >
                          <strong>
                            This activity doesn't require any configuration.
                          </strong>
                        </li>
                        <li class="configurationField">
                          <div class="inputWrapper inputWrapper--tick">
                            <div>
                              <input
                                type="checkbox"
                                value="true"
                                v-model="
                                  fullModeTemplate.method[index].background
                                "
                                @change="
                                  handleBackgroundChange('method', index)
                                "
                                :id="`preview-${activity.suffix}-background`"
                              />
                              <label
                                :for="`preview-${activity.suffix}-background`"
                              >
                                Run in the background
                              </label>
                            </div>
                          </div>
                        </li>
                      </ul>
                    </form>
                  </details>
                </div> -->
              </div>
            </div>
            <ActivityStreamLink />
          </div>
          <div ref="hypothesisWrapper">
            <h3>
              Verification
              <span
                class="hasTooltip hasTooltip--center-right"
                aria-label="Verify your systems state with probes before and after the turbulence phase."
              >
                <HelpCircle />
              </span>
            </h3>
            <div class="experimentStreamWrapper">
              <div class="experimentStreamActions">
                <AssistantButton
                  v-if="possibleRelated.hypothesis.length"
                  :count="possibleRelated.hypothesis.length"
                  @click.prevent="handleRelatedAssistant('hypothesis')"
                />
                <button
                  @click.prevent="openHypothesisSettings"
                  class="button button--icon openExperimentStreamSettings"
                >
                  <SettingsIcon />
                  <span class="screen-reader-text">
                    Open Verification Settings
                  </span>
                </button>
              </div>
              <div class="experimentStream">
                <div
                  v-if="fullModeTemplate.hypothesis.length === 0"
                  class="activityWrapper"
                >
                  <button
                    @click.prevent="addActivity('hypothesis', 'before', 0)"
                    class="activitySettings activitySettings--empty"
                  >
                    Your verification section is currently empty.<br />
                    <span>Add probes</span>
                  </button>
                </div>
                <draggable
                  class="experimentStream__draggable"
                  :list="fullModeTemplate.hypothesis"
                  group="activities"
                  item-key="name"
                  @change="handleDragEvent($event, 'hypothesis')"
                >
                  <template #item="{ element, index }">
                    <div class="activityWrapper">
                      <details
                        :ref="addActivityRef"
                        class="activitySettings"
                        open
                      >
                        <summary class="activitySettings__header">
                          <ActivityFormStatus :array="element.fieldsStatus" />
                          <ActivityHeader
                            :activity="getActivityMeta(element)"
                          />
                          <span class="activitySettings__chevron"
                            ><ChevronDown
                          /></span>
                          <button
                            v-if="index === 0"
                            class="activitySettings__add activitySettings__add--before hasTooltip hasTooltip--top-center"
                            label="Add before"
                            aria-label="Add before"
                            @click.prevent="
                              addActivity('hypothesis', 'before', index)
                            "
                          >
                            <PlusIcon />
                            <span class="screen-reader-text">Add before</span>
                          </button>
                          <button
                            class="activitySettings__add activitySettings__add--after hasTooltip hasTooltip--top-center"
                            label="Add after"
                            aria-label="Add after"
                            @click.prevent="
                              addActivity('hypothesis', 'after', index)
                            "
                          >
                            <PlusIcon />
                            <span class="screen-reader-text">Add after</span>
                          </button>
                          <button
                            class="activitySettings__remove button button--icon hasTooltip hasTooltip--bottom-center"
                            label="Remove activity"
                            aria-label="Remove activity"
                            @click.prevent="removeActivity('hypothesis', index)"
                          >
                            <TrashIcon />
                          </button>
                          <ActivityLink
                            :index="index"
                            :total="fullModeTemplate.hypothesis.length"
                          />
                        </summary>
                        <form class="form">
                          <ul class="configurationFields list-reset">
                            <li
                              v-for="(field, fieldIndex) in element.template
                                .manifest.spec.schema.configuration"
                              class="configurationField"
                              :key="`h-${element.suffix}-${fieldIndex}`"
                            >
                              <CreateExperimentField
                                :configuration="field"
                                :index="fieldIndex"
                                :suffix="element.suffix"
                                @update-configuration="
                                  updateFullModeConfiguration
                                "
                              />
                            </li>
                            <li
                              v-if="
                                temp.manifest.spec.schema.configuration
                                  .length === 0
                              "
                            >
                              <strong>
                                This activity doesn't require any configuration.
                              </strong>
                            </li>
                            <ProbeTolerance
                              :suffix="element.suffix"
                              :index="index"
                              :field-status-index="
                                element.template.manifest.spec.schema
                                  .configuration.length
                              "
                              @update-tolerance="updateTolerance"
                            />
                            <li class="configurationField">
                              <div class="inputWrapper inputWrapper--tick">
                                <div>
                                  <input
                                    type="checkbox"
                                    value="true"
                                    v-model="
                                      fullModeTemplate.hypothesis[index]
                                        .background
                                    "
                                    @change="
                                      handleBackgroundChange(
                                        'hypothesis',
                                        index
                                      )
                                    "
                                    :id="`preview-${element.suffix}-background`"
                                  />
                                  <label
                                    :for="`preview-${element.suffix}-background`"
                                  >
                                    Run in the background
                                  </label>
                                </div>
                              </div>
                            </li>
                          </ul>
                        </form>
                      </details>
                    </div>
                  </template>
                </draggable>
                <div
                  class="experimentStreamSettings"
                  :class="{
                    'experimentStreamSettings--hidden':
                      !areHypothesisSettingsDisplayed,
                  }"
                >
                  <form class="form">
                    <div class="inputWrapper">
                      <label for="verificationSettingsStrategy">
                        Verification Strategy
                      </label>
                      <select
                        id="verificationSettingsStrategy"
                        name="verificationSettingsStrategy"
                        v-model="experiment!.runtime!.hypothesis!.strategy"
                      >
                        <option value="default">
                          Before and after turbulence (default)
                        </option>
                        <option value="before-method-only">
                          Before turbulence
                        </option>
                        <option value="after-method-only">
                          After turbulence
                        </option>
                        <option value="during-method-only">
                          Once during turbulence
                        </option>
                        <option value="continuously">Continuously</option>
                      </select>
                      <p class="inputWrapper__help">
                        When do you want to run your verification?
                      </p>
                    </div>
                    <div
                      class="inputWrapper"
                      :class="{
                        'inputWrapper--disabled':
                          experiment?.runtime?.hypothesis?.strategy !==
                          'continuously',
                      }"
                    >
                      <label for="verificationSettingsFrequency">
                        Frequency
                        <span class="required">Required</span>
                      </label>
                      <input
                        type="number"
                        id="verificationSettingsFrequency"
                        name="verificationSettingsFrequency"
                        v-model="experiment!.runtime!.hypothesis!.frequency"
                      />
                      <p class="inputWrapper__help">
                        Number of seconds before Reliably runs your verification
                        again, if your strategy is "Continuously".
                      </p>
                    </div>
                    <div
                      class="inputWrapper inputWrapper--tick"
                      :class="{
                        'inputWrapper--disabled':
                          experiment?.runtime?.hypothesis?.strategy !==
                          'continuously',
                      }"
                    >
                      <div>
                        <input
                          type="checkbox"
                          id="verificationSettingsFailFast"
                          name="verificationSettingsFailFast"
                          v-model="experiment!.runtime!.hypothesis!.fail_fast"
                        />
                        <label for="verificationSettingsFailFast">
                          Stop experiment if verification fails
                        </label>
                      </div>
                      <p class="inputWrapper__help">
                        If your strategy is "Continuously", decide if the
                        experiment should stop after a failed verification.
                      </p>
                    </div>
                  </form>
                  <button
                    @click.prevent="closeHypothesisSettings"
                    class="button button--icon"
                  >
                    <XIcon />
                    <span class="screen-reader-text">
                      Close Hypothesis Settings
                    </span>
                  </button>
                </div>
              </div>
            </div>
            <ActivityStreamLink />
          </div>
          <div ref="rollbacksWrapper">
            <h3>
              Rollbacks
              <span
                class="hasTooltip hasTooltip--center-right"
                aria-label="Use rollbacks at the end of your experiments to play actions that will put it back in its original state."
              >
                <HelpCircle />
              </span>
            </h3>
            <div class="experimentStreamWrapper">
              <div class="experimentStreamActions">
                <AssistantButton
                  v-if="possibleRelated.rollbacks.length"
                  :count="possibleRelated.rollbacks.length"
                  @click.prevent="handleRelatedAssistant('rollbacks')"
                />
                <button
                  class="button button--icon openExperimentStreamSettings"
                  @click.prevent="openRollbacksSettings"
                >
                  <SettingsIcon />
                  <span class="screen-reader-text">
                    Open Rollbacks Settings
                  </span>
                </button>
              </div>
              <div class="experimentStream">
                <div
                  v-if="fullModeTemplate.rollbacks.length === 0"
                  class="activityWrapper"
                >
                  <button
                    @click.prevent="addActivity('rollbacks', 'before', 0)"
                    class="activitySettings activitySettings--empty"
                  >
                    Your rollbacks are currently empty.<br />
                    <span>Add actions</span>
                  </button>
                </div>
                <draggable
                  class="experimentStream__draggable"
                  :list="fullModeTemplate.rollbacks"
                  group="activities"
                  item-key="name"
                  @change="handleDragEvent($event, 'rollbacks')"
                >
                  <template #item="{ element, index }">
                    <div class="activityWrapper">
                      <details
                        :ref="addActivityRef"
                        class="activitySettings"
                        open
                      >
                        <summary class="activitySettings__header">
                          <ActivityFormStatus :array="element.fieldsStatus" />
                          <ActivityHeader
                            :activity="getActivityMeta(element)"
                          />
                          <span class="activitySettings__chevron"
                            ><ChevronDown
                          /></span>
                          <button
                            v-if="index === 0"
                            class="activitySettings__add activitySettings__add--before hasTooltip hasTooltip--top-center"
                            label="Add before"
                            aria-label="Add before"
                            @click.prevent="
                              addActivity('rollbacks', 'before', index)
                            "
                          >
                            <PlusIcon />
                            <span class="screen-reader-text">Add before</span>
                          </button>
                          <button
                            class="activitySettings__add activitySettings__add--after hasTooltip hasTooltip--top-center"
                            label="Add after"
                            aria-label="Add after"
                            @click.prevent="
                              addActivity('rollbacks', 'after', index)
                            "
                          >
                            <PlusIcon />
                            <span class="screen-reader-text">Add after</span>
                          </button>
                          <button
                            class="activitySettings__remove button button--icon hasTooltip hasTooltip--bottom-center"
                            label="Remove activity"
                            aria-label="Remove activity"
                            @click.prevent="removeActivity('rollbacks', index)"
                          >
                            <TrashIcon />
                          </button>
                          <ActivityLink
                            :index="index"
                            :total="fullModeTemplate.rollbacks.length"
                          />
                        </summary>
                        <form class="form">
                          <ul class="configurationFields list-reset">
                            <li
                              v-for="(field, fieldIndex) in element.template
                                .manifest.spec.schema.configuration"
                              class="configurationField"
                              :key="`r-${element.suffix}-${fieldIndex}`"
                            >
                              <CreateExperimentField
                                :configuration="field"
                                :index="fieldIndex"
                                :suffix="element.suffix"
                                @update-configuration="
                                  updateFullModeConfiguration
                                "
                              />
                            </li>
                            <li
                              v-if="
                                temp.manifest.spec.schema.configuration
                                  .length === 0
                              "
                            >
                              <strong>
                                This activity doesn't require any configuration.
                              </strong>
                            </li>
                            <li class="configurationField">
                              <div class="inputWrapper inputWrapper--tick">
                                <div>
                                  <input
                                    type="checkbox"
                                    value="true"
                                    v-model="
                                      fullModeTemplate.rollbacks[index]
                                        .background
                                    "
                                    @change="
                                      handleBackgroundChange('rollbacks', index)
                                    "
                                    :id="`preview-${element.suffix}-background`"
                                  />
                                  <label
                                    :for="`preview-${element.suffix}-background`"
                                  >
                                    Run in the background
                                  </label>
                                </div>
                              </div>
                            </li>
                          </ul>
                        </form>
                      </details>
                    </div>
                  </template>
                </draggable>
                <div
                  class="experimentStreamSettings"
                  :class="{
                    'experimentStreamSettings--hidden':
                      !areRollbacksSettingsDisplayed,
                  }"
                >
                  <form class="form">
                    <div class="inputWrapper">
                      <label for="rollbacksSettingsStrategy">
                        Rollbacks Strategy
                      </label>
                      <select
                        id="rollbacksSettingsStrategy"
                        name="rollbacksSettingsStrategy"
                        v-model="experiment!.runtime!.rollbacks!.strategy"
                      >
                        <option value="default">
                          If experiment didn't deviate (default)
                        </option>
                        <option value="always">Always (recommended)</option>
                        <option value="never">Never</option>
                        <option value="deviated">If experiment deviated</option>
                      </select>
                      <p class="inputWrapper__help">
                        When do you want to run your rollbacks?
                      </p>
                    </div>
                  </form>
                  <button
                    @click.prevent="closeRollbacksSettings"
                    class="button button--icon"
                  >
                    <XIcon />
                    <span class="screen-reader-text">
                      Close Rollbacks Settings
                    </span>
                  </button>
                </div>
              </div>
            </div>
            <ActivityStreamLink :last="true" />
          </div>
        </section>
      </div>
      <section class="experimentSave">
        <button
          @click.prevent="createExperiment"
          class="button button--primary"
          :disabled="isSubmitDisabled"
        >
          Save experiment
        </button>
      </section>
    </div>
  </article>
  <NoData v-else message="We couldn't find an experiment with this ID." />
  <ModalWindow
    v-if="isPopulateHypothesisDisplayed"
    :isUnlimited="true"
    :hasCloseButton="true"
    @close="closePopulateHypothesis"
  >
    <template #title>Add a probe to your verification</template>
    <template #content>
      <ActivitySelector
        to="hypothesis"
        :where="populateType!"
        :index="populateIndex!"
        @add-activity="insertActivity"
        @close="closePopulateHypothesis"
      />
    </template>
  </ModalWindow>
  <ModalWindow
    v-if="isPopulateWarmupDisplayed"
    :isUnlimited="true"
    :hasCloseButton="true"
    @close="closePopulateWarmup"
  >
    <template #title>Add an action or probe to your warm up</template>
    <template #content>
      <ActivitySelector
        to="warmup"
        :where="populateType!"
        :index="populateIndex!"
        @add-activity="insertActivity"
        @close="closePopulateWarmup"
      />
    </template>
  </ModalWindow>
  <ModalWindow
    v-if="isPopulateMethodDisplayed"
    :isUnlimited="true"
    :hasCloseButton="true"
    @close="closePopulateMethod"
  >
    <template #title>Add an action or probe to your turbulence</template>
    <template #content>
      <ActivitySelector
        to="method"
        :where="populateType!"
        :index="populateIndex!"
        @add-activity="insertActivity"
        @close="closePopulateMethod"
      />
    </template>
  </ModalWindow>
  <ModalWindow
    v-if="isPopulateRollbacksDisplayed"
    :isUnlimited="true"
    :hasCloseButton="true"
    @close="closePopulateRollbacks"
  >
    <template #title>Add an action to your rollbacks</template>
    <template #content>
      <ActivitySelector
        to="rollbacks"
        :where="populateType!"
        :index="populateIndex!"
        @add-activity="insertActivity"
        @close="closePopulateRollbacks"
      />
    </template>
  </ModalWindow>
  <ModalWindow
    v-if="areRelatedActivitiesDisplayed"
    :specialWidth="84.8"
    :hasCloseButton="true"
    @close="closeRelatedActivities"
  >
    <template #title>Reliably Assistant message</template>
    <template #content>
      <RelatedActivitiesModal
        v-if="areRelatedTemplatesReady"
        :related="(relatedActivitiesTemplates as RelatedTemplates)"
        :origin="experiment!.title"
        @add-activities="addRelatedActivities"
        @discard="closeRelatedActivities"
      />
    </template>
  </ModalWindow>
  <ModalWindow
    v-if="isRelatedAssistantDisplayed"
    :specialWidth="84.8"
    :hasCloseButton="true"
    @close="closeRelatedAssistant"
  >
    <template #title>Reliably Assistant message</template>
    <template #content>
      <RelatedActivitiesModal
        v-if="areRelatedTemplatesReady"
        :related="(relatedActivitiesTemplates as RelatedTemplates)"
        :origin="experiment?.title"
        :destination="relatedActivitiesDestination"
        @add-activities="addRelatedActivities"
        @discard="discardActivitiesFromAssistant"
      />
    </template>
  </ModalWindow>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, watch } from "vue";
import { useStore } from "@nanostores/vue";
import draggable from "vuedraggable";

import type {
  Configuration,
  EnvConfiguration,
  ExperimentDefinition,
  Contributions,
  Probe,
  Action,
  Runtime,
} from "@/types/experiments";

import type {
  Template,
  RelatedActivity,
  RelatedTemplates,
} from "@/types/templates";
import type {
  Activity,
  TemplateActivity,
  ActivityBlock,
  DraggableChangeEvent,
} from "@/types/ui-types";
import type { Notification } from "@/types/ui-types";

import {
  template,
  relatedTemplates,
  fetchActionTemplate,
  fetchRelatedActionTemplates,
} from "@/stores/templates";
import { importExperiment } from "@/stores/experiments";
import { addNotification } from "@/stores/notifications";

import CreateExperimentField from "@/components/custom-templates/CreateExperimentField.vue";
import ExperimentContributions from "@/components/experiments/ExperimentContributions.vue";
import ActivitySelector from "@/components/starters/ActivitySelector.vue";
import ActivityHeader from "@/components/starters/ActivityHeader.vue";
import RelatedActivitiesModal from "@/components/starters/RelatedActivitiesModal.vue";
import ActivityFormStatus from "@/components/starters/ActivityFormStatus.vue";
import ActivityLink from "@/components/starters/ActivityLink.vue";
import ActivityStreamLink from "@/components/starters/ActivityStreamLink.vue";
import ProbeTolerance from "@/components/starters/ProbeTolerance.vue";
import ExperimentTags from "@/components/experiments/ExperimentTags.vue";
import LoadingPlaceholder from "@/components/_ui/LoadingPlaceholder.vue";
import NoData from "@/components/_ui/NoData.vue";
import ModalWindow from "@/components/_ui/ModalWindow.vue";
import AssistantButton from "@/components/_ui/AssistantButton.vue";
import ChevronDown from "@/components/svg/ChevronDown.vue";
import PlusIcon from "@/components/svg/PlusIcon.vue";
import TrashIcon from "@/components/svg/TrashIcon.vue";
import HelpCircle from "@/components/svg/HelpCircle.vue";
import SettingsIcon from "@/components/svg/SettingsIcon.vue";
import XIcon from "@/components/svg/XIcon.vue";

import { hasProp } from "@/utils/objects";

const isLoading = ref(true);
const action = ref<string | null>(null);
const temp = useStore(template);
const starterType = ref<string>("");
const experiment = ref<ExperimentDefinition | null>(null);
const relatedActivities = ref<RelatedActivity[]>([]);
const relatedActivitiesTemplates = useStore(relatedTemplates);
const areRelatedTemplatesReady = ref<boolean>(false);

const fullModeTemplate = ref<{
  hypothesis: TemplateActivity[];
  warmup: TemplateActivity[];
  method: TemplateActivity[];
  rollbacks: TemplateActivity[];
  configuration: Configuration;
}>({
  hypothesis: [],
  warmup: [],
  method: [],
  rollbacks: [],
  configuration: {},
});

const possibleRelated = ref<{
  hypothesis: RelatedActivity[];
  warmup: RelatedActivity[];
  method: RelatedActivity[];
  rollbacks: RelatedActivity[];
}>({
  hypothesis: [],
  warmup: [],
  method: [],
  rollbacks: [],
});

function getCurrentId() {
  let location = window.location;
  let params = new URLSearchParams(location.search);
  if (params.has("activity")) {
    action.value = params.get("activity");
  }
}

async function getTemplate() {
  if (action.value) {
    await fetchActionTemplate(action.value);
  }
}

async function setExperiment() {
  if (temp.value !== null) {
    experiment.value = temp.value.manifest.spec
      .template as ExperimentDefinition;
    if (experiment.value["steady-state-hypothesis"] === undefined) {
      experiment.value["steady-state-hypothesis"] = {
        title: "Steady-State Hypothesis",
        probes: [],
      };
    }
    if (experiment.value.method === undefined) {
      experiment.value.method = [];
    }
    if (experiment.value.rollbacks === undefined) {
      experiment.value.rollbacks = [];
    }

    starterType.value = "method";
    if (experiment.value.method.length === 0) {
      if (experiment.value["steady-state-hypothesis"].probes!.length) {
        starterType.value = "hypothesis";
      } else if (experiment.value.rollbacks.length) {
        starterType.value = "rollbacks";
      }
    }

    Object.keys(experiment.value.configuration!).forEach((k) => {
      // We're suffixing experiment configuration entries
      // and corresponding method arguments
      const tmp = experiment.value!.configuration![k];
      let newKey: string = `${k}_M001`;
      if (starterType.value === "hypothesis") {
        newKey = `${k}_H001`;
      } else if (starterType.value === "rollbacks") {
        newKey = `${k}_R001`;
      }
      experiment.value!.configuration![newKey] = tmp;
      delete experiment.value!.configuration![k];
      let value: string = "";
      if (starterType.value === "method") {
        value = (
          experiment.value!.method![0].provider.arguments! as {
            [key: string]: string;
          }
        )[k]; // Looks like "${something}"
      } else if (starterType.value === "hypothesis") {
        value = (
          experiment.value!["steady-state-hypothesis"]?.probes![0].provider
            .arguments! as {
            [key: string]: string;
          }
        )[k];
      } else if (starterType.value === "rollbacks") {
        value = (
          experiment.value!.rollbacks![0].provider.arguments! as {
            [key: string]: string;
          }
        )[k];
      }

      if (starterType.value === "method") {
        const newValue = [
          value.slice(0, value.length - 1),
          "_M001",
          value.slice(value.length - 1),
        ].join(""); // Looks like "${something_M001}"
        (
          experiment.value!.method![0].provider.arguments! as {
            [key: string]: string;
          }
        )[k] = newValue;
      } else if (starterType.value === "hypothesis") {
        const newValue = [
          value.slice(0, value.length - 1),
          "_H001",
          value.slice(value.length - 1),
        ].join(""); // Looks like "${something_H001}"
        (
          experiment.value!["steady-state-hypothesis"]?.probes![0].provider
            .arguments! as {
            [key: string]: string;
          }
        )[k] = newValue;
      } else if (starterType.value === "rollbacks") {
        const newValue = [
          value.slice(0, value.length - 1),
          "_R001",
          value.slice(value.length - 1),
        ].join(""); // Looks like "${something_R001}"
        (
          experiment.value!.rollbacks![0].provider.arguments! as {
            [key: string]: string;
          }
        )[k] = newValue;
      }
    });

    // Set experiment runtime
    const defaultRuntime: Runtime = {
      hypothesis: {
        strategy: "default",
        frequency: 1,
        fail_fast: false,
      },
      rollbacks: {
        strategy: "default",
      },
    };
    if (experiment.value.runtime === undefined) {
      experiment.value.runtime = defaultRuntime;
    } else {
      if (!experiment.value.runtime.rollbacks) {
        experiment.value.runtime.rollbacks = defaultRuntime.rollbacks;
      } else {
        if (experiment.value.runtime.rollbacks.strategy === undefined) {
          experiment.value.runtime.rollbacks.strategy =
            defaultRuntime.rollbacks!.strategy;
        }
      }

      if (!experiment.value.runtime.hypothesis) {
        experiment.value.runtime.hypothesis = defaultRuntime.hypothesis;
      } else {
        if (experiment.value.runtime.hypothesis.strategy === undefined) {
          experiment.value.runtime.hypothesis.strategy =
            defaultRuntime.hypothesis!.strategy;
        }
        if (experiment.value.runtime.hypothesis.frequency === undefined) {
          experiment.value.runtime.hypothesis.frequency =
            defaultRuntime.hypothesis!.frequency;
        }
        if (experiment.value.runtime.hypothesis.fail_fast === undefined) {
          experiment.value.runtime.hypothesis.fail_fast =
            defaultRuntime.hypothesis!.fail_fast;
        }
      }
    }

    // Handle related activities
    if (temp.value.manifest.spec.related) {
      temp.value.manifest.spec.related.forEach((a: RelatedActivity) => {
        relatedActivities.value.push({
          name: a.name,
          block: a.block,
        });
      });
      await fetchRelatedActionTemplates(relatedActivities.value);
      areRelatedTemplatesReady.value = true;
      if (relatedActivities.value.length) {
        openRelatedActivities();
      }
    }
  }
}

const setMetaData = () => {
  let title = "Template · Reliably";
  if (temp.value !== undefined && temp.value !== null) {
    title = `Create experiment from template ${temp.value.manifest.metadata.name} · Reliably`;
  }
  document.title = title;
};

const editTitle = ref<boolean>(false);
const experimentTitle = ref<string>("");
function toggleEditTitle() {
  editTitle.value = !editTitle.value;
}
function getExperimentTitle() {
  if (experiment.value) {
    experimentTitle.value = experiment.value.title;
  }
}
function saveTitle() {
  if (experiment.value !== null) {
    experiment.value.title = experimentTitle.value;
    toggleEditTitle();
  }
}

const editDescription = ref<boolean>(false);
const experimentDescription = ref<string>("");
function toggleEditDescription() {
  editDescription.value = !editDescription.value;
}
function getExperimentDescription() {
  if (experiment.value) {
    experimentDescription.value = experiment.value.description;
  }
}
function saveDescription() {
  if (experiment.value !== null) {
    experiment.value.description = experimentDescription.value;
    toggleEditDescription();
  }
}

const contributions = ref<Contributions>({
  availability: "none",
  latency: "none",
  security: "none",
  errors: "none",
});
function getExperimentContributions() {
  const c: Contributions | undefined = experiment.value?.contributions;
  if (c !== undefined && Object.keys(c).length) {
    contributions.value = c;
  } else {
    experiment.value!.contributions = contributions.value;
  }
}
watch(contributions, () => {
  experiment.value!.contributions = contributions.value;
});

const tags = ref<string[]>([]);
function getExperimentTags() {
  const t: string[] | undefined = experiment.value?.tags;
  if (t !== undefined) {
    tags.value = t;
  }
}
watch(tags, () => {
  experiment.value!.tags = tags.value;
});

function handleBackgroundChange(where: string, index: number) {
  if (where === "hypothesis") {
    const background: boolean =
      fullModeTemplate.value.hypothesis[index].background;
    experiment.value!["steady-state-hypothesis"]!.probes![index].background =
      background;
  } else if (where === "method") {
    const background: boolean = fullModeTemplate.value.method[index].background;
    experiment.value!.method![index].background = background;
  } else {
    if (where === "rollbacks") {
      const background: boolean =
        fullModeTemplate.value.rollbacks[index].background;
      experiment.value!.rollbacks![index].background = background;
    }
  }
}

function setRequiredFieldStatus(t: Template): boolean[] {
  const arr: boolean[] = [];
  t.manifest.spec.schema.configuration.forEach((field) => {
    if (field.required) {
      if (field.default !== null && field.default !== "") {
        arr.push(true);
      } else {
        arr.push(false);
      }
    } else {
      arr.push(true);
    }
  });
  return arr;
}
const isSubmitDisabled = computed<boolean>(() => {
  const isHypothesisReady: boolean = fullModeTemplate.value.hypothesis.every(
    (h) => {
      return h.fieldsStatus.every(Boolean);
    }
  );
  if (!isHypothesisReady) {
    return true;
  } else {
    const isMethodReady: boolean = fullModeTemplate.value.method.every((m) => {
      return m.fieldsStatus.every(Boolean);
    });
    if (!isMethodReady) {
      return true;
    } else {
      const isRollbacksReady: boolean = fullModeTemplate.value.rollbacks.every(
        (r) => {
          return r.fieldsStatus.every(Boolean);
        }
      );
      if (!isRollbacksReady) {
        return true;
      } else {
        const isWarmupReady: boolean = fullModeTemplate.value.warmup.every(
          (r) => {
            return r.fieldsStatus.every(Boolean);
          }
        );
        return !isWarmupReady;
      }
    }
  }
});

async function createExperiment() {
  if (experiment.value !== null) {
    if (action.value !== null) {
      postProcessExperiment(experiment.value);
    }
    importExperiment({ experiment: JSON.stringify(experiment.value) });
  }
}

const suffixCounter = ref<number>(1);
function initializeForm() {
  if (temp.value !== null) {
    let suffixPrefix = "M";
    if (starterType.value === "hypothesis") {
      suffixPrefix = "H";
    } else if (starterType.value === "rollbacks") {
      suffixPrefix = "R";
    }
    const suffix: string = `${suffixPrefix}${suffixCounter.value
      .toString()
      .padStart(3, "0")}`;
    const fieldsStatus = setRequiredFieldStatus(temp.value as Template);
    const formInfo = {
      template: temp.value,
      suffix: suffix,
      fieldsStatus: fieldsStatus,
      background: false,
    };
    if (starterType.value === "method") {
      fullModeTemplate.value.method.push(formInfo);
    } else if (starterType.value === "hypothesis") {
      fullModeTemplate.value.hypothesis.push(formInfo);
    } else if (starterType.value === "rollbacks") {
      fullModeTemplate.value.rollbacks.push(formInfo);
    }
    const existingKeys = Object.keys(experiment.value!.configuration!);
    existingKeys.forEach((key) => {
      const suffixedKey: string = `key_${suffix}`;
      fullModeTemplate.value.configuration[suffixedKey] =
        experiment.value!.configuration![key];
    });
  }
  suffixCounter.value++;
}

const isPopulateHypothesisDisplayed = ref<boolean>(false);
function openPopulateHypothesis() {
  isPopulateHypothesisDisplayed.value = true;
}
function closePopulateHypothesis() {
  isPopulateHypothesisDisplayed.value = false;
}

const areHypothesisSettingsDisplayed = ref<boolean>(false);
function openHypothesisSettings() {
  areHypothesisSettingsDisplayed.value = true;
}
function closeHypothesisSettings() {
  areHypothesisSettingsDisplayed.value = false;
}

const populateIndex = ref<number | null>(null);
const populateType = ref<string | null>(null);

const isPopulateMethodDisplayed = ref<boolean>(false);
function openPopulateMethod() {
  isPopulateMethodDisplayed.value = true;
}
function closePopulateMethod() {
  isPopulateMethodDisplayed.value = false;
}

const isPopulateWarmupDisplayed = ref<boolean>(false);
function openPopulateWarmup() {
  isPopulateWarmupDisplayed.value = true;
}
function closePopulateWarmup() {
  isPopulateWarmupDisplayed.value = false;
}

const isPopulateRollbacksDisplayed = ref<boolean>(false);
function openPopulateRollbacks() {
  isPopulateRollbacksDisplayed.value = true;
}
function closePopulateRollbacks() {
  isPopulateRollbacksDisplayed.value = false;
}

const areRollbacksSettingsDisplayed = ref<boolean>(false);
function openRollbacksSettings() {
  areRollbacksSettingsDisplayed.value = true;
}
function closeRollbacksSettings() {
  areRollbacksSettingsDisplayed.value = false;
}

const areRelatedActivitiesDisplayed = ref<boolean>(false);
function openRelatedActivities() {
  areRelatedActivitiesDisplayed.value = true;
}
function closeRelatedActivities() {
  // Reset related activities
  relatedActivities.value = [];
  areRelatedActivitiesDisplayed.value = false;
}
function addRelatedActivities(ids?: string[], block?: ActivityBlock) {
  // if IDs are provided, we only want to insert those
  if (ids) {
    relatedActivities.value = [];
    ids.forEach((id) => {
      relatedActivities.value.push({
        block: block,
        name: id,
      });
    });
  }
  if (relatedActivities.value) {
    // for (const a of relatedActivities.value) {
    //   const t: Template = relatedActivitiesTemplates.value;
    //   handleInsertActivity(null);
    // }
    relatedActivities.value.forEach((a) => {
      let index: number = 0;
      if (a.block === "method") {
        index = fullModeTemplate.value.method.length;
      } else if (a.block === "hypothesis") {
        index = fullModeTemplate.value.hypothesis.length;
      } else if (a.block === "rollbacks") {
        index = fullModeTemplate.value.rollbacks.length;
      } else if (a.block === "warmup") {
        index = fullModeTemplate.value.warmup.length;
      }
      handleInsertActivity(
        null,
        a.block!,
        index,
        relatedActivitiesTemplates.value[a.name] as Template
      );
    });
  }
  closeRelatedActivities();
  if (block) {
    discardActivitiesFromAssistant(block, ids);
  }
}

const isRelatedAssistantDisplayed = ref<boolean>(false);
const relatedActivitiesDestination = ref<ActivityBlock | null>(null);
function openRelatedAssistant() {
  isRelatedAssistantDisplayed.value = true;
}
function closeRelatedAssistant() {
  relatedActivities.value = [];
  relatedActivitiesDestination.value = null;
  isRelatedAssistantDisplayed.value = false;
}
function discardActivitiesFromAssistant(block?: ActivityBlock, ids?: string[]) {
  if (block) {
    if (ids) {
      ids.forEach((id) => {
        const index = possibleRelated.value[block].findIndex((r) => {
          return r.name === id;
        });
        if (index > -1) {
          possibleRelated.value[block].splice(index, 1);
        }
      });
    } else {
      possibleRelated.value[block] = [];
    }
  }
  relatedActivities.value = [];
  closeRelatedAssistant();
}

// Drag and drop
// moveActivityTo is used to temporarily store an activity destination
// when it's moved from one stream ("block") to another
// Indeed, Draggable first triggers to "added" event , meaning we can store the
// destination first, then triggers the "removed" event, which we use to pick
// the activity
const moveActivityTo = ref<{
  index: number;
  block: ActivityBlock;
} | null>(null);

function handleDragEvent(event: DraggableChangeEvent, block: ActivityBlock) {
  if (event.moved) {
    const moved = event.moved;
    console.log(
      `item moved from ${moved.oldIndex} to ${moved.newIndex} inside ${block}`
    );
    if (block === "method") {
      // We need to account for the number of activities in the warm up
      const warmupLength: number = fullModeTemplate.value.warmup.length;
      const target: number = moved.oldIndex + warmupLength;
      const destination: number = moved.newIndex + warmupLength;
      experiment.value!.method!.splice(
        destination,
        0,
        experiment.value!.method!.splice(target, 1)[0]
      );
      console.log(experiment.value?.method);
    } else if (block === "warmup") {
      experiment.value!.method!.splice(
        moved.newIndex,
        0,
        experiment.value!.method!.splice(moved.oldIndex, 1)[0]
      );
      console.log(experiment.value?.method);
    } else if (block === "hypothesis") {
      experiment.value!["steady-state-hypothesis"]!.probes!.splice(
        moved.newIndex,
        0,
        experiment.value!["steady-state-hypothesis"]!.probes!.splice(
          moved.oldIndex,
          1
        )[0]
      );
      console.log(experiment.value?.["steady-state-hypothesis"]?.probes);
    } else if (block === "rollbacks") {
      experiment.value!.rollbacks!.splice(
        moved.newIndex,
        0,
        experiment.value!.rollbacks!.splice(moved.oldIndex, 1)[0]
      );
      console.log(experiment.value?.rollbacks);
    }
  }
  if (event.added) {
    const added = event.added;
    console.log(`element added to ${block} at index ${added.newIndex}`);
    moveActivityTo.value = { index: added.newIndex, block: block };
  }
  if (event.removed) {
    const removed = event.removed;
    console.log(`element removed from ${block} at index ${removed.oldIndex}`);
    // First we store the activity and remove it from the old block
    let activity: Probe | Action | null = null;
    if (block === "method") {
      // We need to account for the number of activities in the warm up
      const warmupLength: number = fullModeTemplate.value.warmup.length;
      const target: number = removed.oldIndex + warmupLength;
      activity = experiment.value!.method![target];
      experiment.value!.method!.splice(target, 1);
      console.log("this is the method with the activity removed");
      console.log(experiment.value?.method);
    } else if (block === "warmup") {
      activity = experiment.value!.method![removed.oldIndex];
      experiment.value!.method!.splice(removed.oldIndex, 1);
      console.log("this is the method with the activity removed");
      console.log(experiment.value?.method);
    } else if (block === "hypothesis") {
      activity =
        experiment.value!["steady-state-hypothesis"]!.probes![removed.oldIndex];
      // When a probe is removed from the SSH,
      // it doesn't need it's tolerance declartion anymore
      delete activity.tolerance;
      delete fullModeTemplate.value[moveActivityTo.value!.block][
        moveActivityTo.value!.index
      ].toleranceType;
      delete fullModeTemplate.value[moveActivityTo.value!.block][
        moveActivityTo.value!.index
      ].tolerance;

      experiment.value!["steady-state-hypothesis"]!.probes!.splice(
        removed.oldIndex,
        1
      );
      console.log("this is the SSH with the activity removed");
      console.log(experiment.value?.["steady-state-hypothesis"]?.probes);
    } else if (block === "rollbacks") {
      activity = experiment.value!.rollbacks![removed.oldIndex];
      experiment.value!.rollbacks!.splice(removed.oldIndex, 1);
      console.log("this is the rollbacks with the activity removed");
      console.log(experiment.value?.rollbacks);
    }
    // Then we insert it in the destination block
    if (activity) {
      if (moveActivityTo.value?.block === "warmup") {
        experiment.value!.method!.splice(
          moveActivityTo.value.index,
          0,
          activity
        );
        console.log("this is the method with the activity added");
        console.log(experiment.value?.method);
      } else if (moveActivityTo.value?.block === "method") {
        // We need to account for the number of activities in the warm up
        const warmupLength: number = fullModeTemplate.value.warmup.length;
        const target: number = moveActivityTo.value.index + warmupLength;
        experiment.value!.method!.splice(target, 0, activity);
        console.log("this is the method with the activity added");
        console.log(experiment.value?.method);
      } else if (moveActivityTo.value?.block === "hypothesis") {
        if (activity.type === "probe") {
          // When a probe is moved to SSH, it requires a tolerance
          fullModeTemplate.value.hypothesis[
            moveActivityTo.value.index
          ].toleranceType = "string";
          fullModeTemplate.value.hypothesis[
            moveActivityTo.value.index
          ].tolerance = "";

          experiment.value!["steady-state-hypothesis"]!.probes!.splice(
            moveActivityTo.value.index,
            0,
            activity
          );
          console.log("this is the SSH with the activity added");
          console.log(experiment.value?.["steady-state-hypothesis"]?.probes);
        } else {
          console.log("reject action");
          // User tried to move an Action to the SSH
          // We don't modify the experiment
          // But we have to revert the change in the template
          moveBackTemplate(
            "hypothesis",
            moveActivityTo.value.index,
            block,
            removed.oldIndex
          );
          const n: Notification = {
            title: "Actions can't be added to your Verification",
            message:
              "The Verification block can only use Probes. Your Action was put back to it's original place.",
            type: "error",
          };
          addNotification(n);
        }
      } else if (moveActivityTo.value?.block === "rollbacks") {
        if (activity.type === "action") {
          experiment.value!.rollbacks!.splice(
            moveActivityTo.value.index,
            0,
            activity
          );
          console.log("this is the rollbacks with the activity added");
          console.log(experiment.value?.rollbacks);
        } else {
          console.log("reject probe");
          // User tried to move a Probe to the rollbacks
          // We don't modify the experiment
          // But we have to revert the change in the template
          moveBackTemplate(
            "rollbacks",
            moveActivityTo.value.index,
            block,
            removed.oldIndex
          );
          const n: Notification = {
            title: "Probes can't be added to your Rollbacks",
            message:
              "The Rollbacks block can only use Actions. Your Probe was put back to it's original place.",
            type: "error",
          };
          addNotification(n);
        }
      }
    }
  }
}

// This function is used to revert an activity to it's original block
// when a move was rejected (moving an Action to the Verification block
// or a Probe to the Rollbacks block).
function moveBackTemplate(
  from: ActivityBlock,
  fromIndex: number,
  to: ActivityBlock,
  toIndex: number
) {
  console.log("moving back activity");
  if (from === "hypothesis") {
    const activity = fullModeTemplate.value.hypothesis[fromIndex];
    fullModeTemplate.value[to].splice(toIndex, 0, activity);
    fullModeTemplate.value.hypothesis.splice(fromIndex, 1);
  } else if (from === "rollbacks") {
    const activity = fullModeTemplate.value.rollbacks[fromIndex];
    fullModeTemplate.value[to].splice(toIndex, 0, activity);
    fullModeTemplate.value.rollbacks.splice(fromIndex, 1);
  }
}

const everyActivity = ref<InstanceType<typeof HTMLDetailsElement>[]>([]);
const hypothesisWrapper = ref();
const warmupWrapper = ref();
const methodWrapper = ref();
const rollbacksWrapper = ref();

function getActivityMeta(activity: TemplateActivity): Activity {
  const metadata = activity.template.manifest.metadata;
  const template = activity.template.manifest.spec.template;

  const id = metadata.name;
  const name = metadata.name;
  const target = metadata.labels[0];
  const category = metadata.labels[metadata.labels.length - 1];
  let type = "";
  const description = template.title;
  let module = "";

  if (template.method && template.method.length) {
    type = template.method[0].type;
  } else if (
    template["steady-state-hypothesis"] &&
    template["steady-state-hypothesis"].probes &&
    template["steady-state-hypothesis"].probes.length
  ) {
    type = template["steady-state-hypothesis"].probes[0].type;
  } else if (template.rollbacks && template.rollbacks.length) {
    type = template.rollbacks[0].type;
  }
  module = type;

  return {
    id: id,
    name: name,
    target: target,
    category: category,
    type: type,
    description: description,
    module: module,
  };
}

function addActivity(to: string, where: string, index: number) {
  populateIndex.value = index;
  populateType.value = where;

  if (to === "hypothesis") {
    openPopulateHypothesis();
  } else if (to === "method") {
    openPopulateMethod();
  } else if (to === "rollbacks") {
    openPopulateRollbacks();
  } else if (to === "warmup") {
    openPopulateWarmup();
  }
}

function removeActivity(from: string, index: number) {
  let activity: Action | Probe | null = null;
  if (from === "method") {
    // As warmup and method ("turbulence") activities all end up
    // in the experiment method, with warmup activities first,
    // we have to compute the index of turbulence activity
    // in the experiment method
    const indexInExperiment = index + fullModeTemplate.value.warmup.length;
    activity = experiment.value?.method![index] as Action | Probe;
    fullModeTemplate.value.method.splice(index, 1);
    experiment.value?.method!.splice(indexInExperiment, 1);
  } else if (from === "warmup") {
    activity = experiment.value?.method![index] as Action | Probe;
    fullModeTemplate.value.warmup.splice(index, 1);
    experiment.value?.method!.splice(index, 1);
  } else if (from === "hypothesis") {
    activity = experiment.value?.["steady-state-hypothesis"]!.probes![
      index
    ] as Probe;
    fullModeTemplate.value.hypothesis.splice(index, 1);
    experiment!.value!["steady-state-hypothesis"]!.probes!.splice(index, 1);
  } else if (from === "rollbacks") {
    activity = experiment.value?.rollbacks![index] as Action;
    fullModeTemplate.value.rollbacks.splice(index, 1);
    experiment.value?.rollbacks!.splice(index, 1);
  }
  if (activity !== null) {
    const args = activity?.provider.arguments as { [key: string]: string };
    removeUnusedArguments(args);
  }
}

function removeUnusedArguments(args: { [key: string]: string }) {
  Object.keys(args).forEach((k) => {
    const argName = args[k].substring(2, args[k].length - 1);
    delete experiment.value?.configuration![argName];
  });
}

async function handleInsertActivity(
  id: string | null,
  to: string,
  index: number,
  template?: Template
) {
  let templateToInsert: Template | null = null;
  if (id) {
    await fetchActionTemplate(id);
    if (temp.value?.manifest.spec.template !== undefined) {
      templateToInsert = temp.value as Template;
    }
  } else if (template) {
    templateToInsert = template;
  }
  // await fetchActionTemplate(id);
  // if (temp.value?.manifest.spec.template !== undefined) {
  if (templateToInsert) {
    const fieldsStatus = setRequiredFieldStatus(templateToInsert);
    const suffixNumber: string = `${suffixCounter.value
      .toString()
      .padStart(3, "0")}`;

    if (to === "method") {
      fullModeTemplate.value.method.splice(index, 0, {
        template: templateToInsert,
        suffix: `M${suffixNumber}`,
        fieldsStatus: fieldsStatus,
        background: false,
      });
      const activity = JSON.parse(
        JSON.stringify(templateToInsert.manifest.spec.template.method![0])
      );
      if (activity.provider.arguments) {
        Object.keys(activity.provider.arguments).forEach((k) => {
          const value = (
            activity.provider.arguments as { [key: string]: string }
          )[k];
          const newValue = [
            value.slice(0, value.length - 1),
            `_M${suffixNumber}`,
            value.slice(value.length - 1),
          ].join(""); // Looks like "${something_M001}"
          (activity.provider.arguments as { [key: string]: string })[k] =
            newValue;
        });
      }
      // As warmup and method ("turbulence") activities all end up
      // in the experiment method, with warmup activities first,
      // we have to compute the index of turbulence activity
      // in the experiment method
      const indexInExperiment = index + fullModeTemplate.value.warmup.length;
      experiment.value?.method!.splice(
        indexInExperiment,
        0,
        activity as Probe | Action
      );
    } else if (to === "warmup") {
      fullModeTemplate.value.warmup.splice(index, 0, {
        template: templateToInsert,
        suffix: `W${suffixNumber}`,
        fieldsStatus: fieldsStatus,
        background: false,
      });
      const activity = JSON.parse(
        JSON.stringify(templateToInsert.manifest.spec.template.method![0])
      );
      if (activity.provider.arguments) {
        Object.keys(activity.provider.arguments).forEach((k) => {
          const value = (
            activity.provider.arguments as { [key: string]: string }
          )[k];
          const newValue = [
            value.slice(0, value.length - 1),
            `_W${suffixNumber}`,
            value.slice(value.length - 1),
          ].join(""); // Looks like "${something_M001}"
          (activity.provider.arguments as { [key: string]: string })[k] =
            newValue;
        });
      }
      experiment.value?.method!.splice(index, 0, activity as Probe | Action);
    } else if (to === "hypothesis") {
      fullModeTemplate.value.hypothesis.splice(index, 0, {
        template: templateToInsert,
        suffix: `H${suffixNumber}`,
        fieldsStatus: fieldsStatus,
        background: false,
        toleranceType: "string",
        tolerance: "",
      });
      const activity = JSON.parse(
        JSON.stringify(templateToInsert.manifest.spec.template.method![0])
      );
      if (activity.provider.arguments) {
        Object.keys(activity.provider.arguments).forEach((k) => {
          const value = (
            activity.provider.arguments as { [key: string]: string }
          )[k];
          const newValue = [
            value.slice(0, value.length - 1),
            `_H${suffixNumber}`,
            value.slice(value.length - 1),
          ].join(""); // Looks like "${something_M001}"
          (activity.provider.arguments as { [key: string]: string })[k] =
            newValue;
        });
      }
      experiment!.value!["steady-state-hypothesis"]!.probes!.splice(
        index,
        0,
        activity as Probe
      );
    } else if (to === "rollbacks") {
      fullModeTemplate.value.rollbacks.splice(index, 0, {
        template: templateToInsert,
        suffix: `R${suffixNumber}`,
        fieldsStatus: fieldsStatus,
        background: false,
      });
      const activity = JSON.parse(
        JSON.stringify(templateToInsert.manifest.spec.template.method![0])
      );
      if (activity.provider.arguments) {
        Object.keys(activity.provider.arguments).forEach((k) => {
          const value = (
            activity.provider.arguments as { [key: string]: string }
          )[k];
          const newValue = [
            value.slice(0, value.length - 1),
            `_R${suffixNumber}`,
            value.slice(value.length - 1),
          ].join(""); // Looks like "${something_M001}"
          (activity.provider.arguments as { [key: string]: string })[k] =
            newValue;
        });
      }
      experiment.value?.rollbacks!.splice(index, 0, activity as Action);
    }
  }
  if (id) {
    // Template was inserted by the user, not by the assistant
    // Handle related activities
    if (templateToInsert!.manifest.spec.related) {
      templateToInsert!.manifest.spec.related.forEach((a: RelatedActivity) => {
        // Check if related activity is already present
        const index = possibleRelated.value[a.block!].findIndex((activity) => {
          return activity.name === a.name;
        });
        // If not, add it
        if (index === -1) {
          possibleRelated.value[a.block!].push({
            name: a.name,
            origin: templateToInsert?.manifest.metadata.name,
          });
        }
      });
    }
  }
}

async function handleRelatedAssistant(block: ActivityBlock) {
  possibleRelated.value[block].forEach((r) => {
    relatedActivities.value.push({
      name: r.name,
      block: block,
      origin: r.origin,
    });
  });
  relatedActivitiesDestination.value = block;
  await fetchRelatedActionTemplates(relatedActivities.value);
  areRelatedTemplatesReady.value = true;
  if (relatedActivities.value) {
    openRelatedAssistant();
  }
}

async function insertActivity(id: string, to: string) {
  let index: number =
    populateType.value === "before"
      ? populateIndex.value!
      : populateIndex.value! + 1;
  await handleInsertActivity(id, to, index);
  // console.log("activity handled");
  // console.log(everyForm.value);
  // console.log(everyActivity.value);
  everyActivity.value.forEach((a) => {
    (a as HTMLDetailsElement).removeAttribute("open");
  });
  openActivityForm(to, index);
  suffixCounter.value++;
}

// This is a workaround to a bug in Vue.Draggable
// where template refs don't work
// See https://github.com/SortableJS/vue.draggable.next/issues/160
function addActivityRef(element: any) {
  console.log("addActivityRef");
  console.log(element);
  console.log("before");
  console.log(everyActivity.value);
  if (everyActivity.value.indexOf(element as HTMLDetailsElement) === -1) {
    console.log("doesn't exist: add");
    everyActivity.value.push(element);
  }
  console.log("after");
  console.log(everyActivity.value);
}

function openActivityForm(where: string, index: number) {
  if (where === "hypothesis") {
    let details = (hypothesisWrapper.value as HTMLElement).querySelectorAll(
      "details"
    );
    if (details[index]) {
      details[index].setAttribute("open", "true");
    }
  } else if (where === "method") {
    let details = (methodWrapper.value as HTMLElement).querySelectorAll(
      "details"
    );
    if (details[index]) {
      details[index].setAttribute("open", "true");
    }
  } else if (where === "warmup") {
    let details = (warmupWrapper.value as HTMLElement).querySelectorAll(
      "details"
    );
    if (details[index]) {
      details[index].setAttribute("open", "true");
    }
  } else if (where === "rollbacks") {
    let details = (rollbacksWrapper.value as HTMLElement).querySelectorAll(
      "details"
    );
    if (details[index]) {
      details[index].setAttribute("open", "true");
    }
  } else if (where === "all") {
    openActivityForm("hypothesis", index);
    openActivityForm("method", index);
    openActivityForm("warmup", index);
    openActivityForm("rollbacks", index);
  }
}

function updateTolerance(
  index: number,
  value: Probe["tolerance"] | null,
  status: { index: number; status: boolean }
) {
  console.log("updateTolerance", index);
  if (experiment.value!["steady-state-hypothesis"]!.probes![index]) {
    if (value === null) {
      delete experiment.value!["steady-state-hypothesis"]!.probes![index]
        .tolerance;
    } else {
      experiment.value!["steady-state-hypothesis"]!.probes![index].tolerance =
        value;
    }
  }
  fullModeTemplate.value.hypothesis[index].fieldsStatus[status.index] =
    status.status;
}

function updateFullModeConfiguration(
  key: string,
  type: string,
  value:
    | string
    | boolean
    | number
    | string[]
    | Configuration
    | EnvConfiguration
    | null,
  index: number,
  newStatus: boolean,
  suffix: string | undefined
) {
  if (experiment.value?.configuration !== undefined) {
    const suffixedKey: string = `${key}_${suffix}`;
    const target = experiment.value.configuration[suffixedKey];
    if (
      hasProp(target as object, "type") &&
      (target as EnvConfiguration).type === "env"
    ) {
      let newKey: string = (
        experiment.value.configuration[suffixedKey] as EnvConfiguration
      ).key;
      if (suffix !== undefined) {
        newKey = newKey.endsWith(suffix) ? newKey : `${newKey}_${suffix}`;
      }
      (experiment.value.configuration[suffixedKey] as EnvConfiguration).key =
        newKey;
      if (value !== null && value !== undefined) {
        (
          experiment.value.configuration[suffixedKey] as EnvConfiguration
        ).default = value;
      } else {
        const evt = (
          experiment.value.configuration[suffixedKey] as EnvConfiguration
        ).env_var_type;
        if (evt === "int" || evt === "float" || evt === "bool") {
          delete (
            experiment.value.configuration[suffixedKey] as EnvConfiguration
          ).default;
        } else if (evt === "str") {
          (
            experiment.value.configuration[suffixedKey] as EnvConfiguration
          ).default = "";
        } else if (evt === "json") {
          (
            experiment.value.configuration[suffixedKey] as EnvConfiguration
          ).default = null;
        } else {
          delete (
            experiment.value.configuration[suffixedKey] as EnvConfiguration
          ).default;
        }
      }
    } else {
      let evt: string = "";
      if (type === "string") {
        evt = "str";
      } else if (type === "integer") {
        evt = "int";
      } else if (type === "float") {
        evt = "float";
      } else if (type === "boolean") {
        evt = "bool";
      } else if (type === "object") {
        evt = "json";
      }
      if (value !== null && value !== undefined) {
        experiment.value.configuration[suffixedKey] = {
          key: suffixedKey.toUpperCase(),
          type: "env",
          env_var_type: evt,
          default: value,
        };
      } else if (evt === "int" || evt === "float" || evt === "bool") {
        experiment.value.configuration[suffixedKey] = {
          key: suffixedKey.toUpperCase(),
          type: "env",
          env_var_type: evt,
        };
      } else if (evt === "str") {
        experiment.value.configuration[suffixedKey] = {
          key: suffixedKey.toUpperCase(),
          type: "env",
          env_var_type: evt,
          default: "",
        };
      } else if (evt === "json") {
        experiment.value.configuration[suffixedKey] = {
          key: suffixedKey.toUpperCase(),
          type: "env",
          env_var_type: evt,
          default: null,
        };
      } else {
        experiment.value.configuration[suffixedKey] = {
          key: suffixedKey.toUpperCase(),
          type: "env",
          env_var_type: evt,
        };
      }
    }
  }
  if (suffix) {
    // if (suffix.startsWith("H")) {
    //   const i = fullModeTemplate.value.hypothesis.findIndex((entry) => {
    //     return entry.suffix === suffix;
    //   });
    //   fullModeTemplate.value.hypothesis[i].fieldsStatus[index] = newStatus;
    // } else if (suffix.startsWith("W")) {
    //   const i = fullModeTemplate.value.warmup.findIndex((entry) => {
    //     return entry.suffix === suffix;
    //   });
    //   fullModeTemplate.value.warmup[i].fieldsStatus[index] = newStatus;
    // } else if (suffix.startsWith("M")) {
    //   const i = fullModeTemplate.value.method.findIndex((entry) => {
    //     return entry.suffix === suffix;
    //   });
    //   fullModeTemplate.value.method[i].fieldsStatus[index] = newStatus;
    // } else if (suffix.startsWith("R")) {
    //   const i = fullModeTemplate.value.rollbacks.findIndex((entry) => {
    //     return entry.suffix === suffix;
    //   });
    //   fullModeTemplate.value.rollbacks[i].fieldsStatus[index] = newStatus;
    // }
    let i: number | null = 0;
    i = fullModeTemplate.value.hypothesis.findIndex((entry) => {
      return entry.suffix === suffix;
    });
    if (i > -1) {
      fullModeTemplate.value.hypothesis[i].fieldsStatus[index] = newStatus;
    } else {
      i = fullModeTemplate.value.warmup.findIndex((entry) => {
        return entry.suffix === suffix;
      });
      if (i > -1) {
        fullModeTemplate.value.warmup[i].fieldsStatus[index] = newStatus;
      } else {
        i = fullModeTemplate.value.method.findIndex((entry) => {
          return entry.suffix === suffix;
        });
        if (i > -1) {
          fullModeTemplate.value.method[i].fieldsStatus[index] = newStatus;
        } else {
          i = fullModeTemplate.value.rollbacks.findIndex((entry) => {
            return entry.suffix === suffix;
          });
          if (i > -1) {
            fullModeTemplate.value.rollbacks[i].fieldsStatus[index] = newStatus;
          }
        }
      }
    }
  }
}

/*
 * postProcessExperiment() delete the method arguments for which the
 * configuration environment variable provides no default value.
 * It also deletes the environment variable.
 * This aims at preventing unwanted behaviours when Chaos Toolkit runs the
 * experiment and expects a null value when no default is set, while maintaining
 * the Reliably app behaviour of not setting a default value to null when none
 * is provided.
 * IT SHOULD ONLY BE CALLED WHEN THE TEMPLATE HAS BEEN CALLED FROM A STARTER,
 * that is if action.value !== null and id.value === undefined
 * (one should never go without the other).
 */
function postProcessExperiment(e: ExperimentDefinition) {
  if (e.configuration !== undefined) {
    const keys = Object.keys(e.configuration);
    const keysCopy = [...keys];
    const ssh = e["steady-state-hypothesis"];
    const method = e.method;
    const rollbacks = e.rollbacks;
    const activitiesArray = [];
    if (ssh !== undefined && ssh.probes !== undefined && ssh.probes.length) {
      activitiesArray.push(...ssh.probes);
    }
    if (method !== undefined && method.length) {
      activitiesArray.push(...method);
    }
    if (rollbacks !== undefined && rollbacks?.length) {
      activitiesArray.push(...rollbacks);
    }
    activitiesArray.forEach((a) => {
      const args = a.provider.arguments;
      if (args !== undefined) {
        keysCopy.forEach((key) => {
          if (
            e.configuration![key] &&
            (e.configuration![key] as EnvConfiguration).default === undefined
          ) {
            delete (args as { [key: string]: string })[key];
            delete e.configuration![key];
          }
        });
      }
    });
  }
}

onMounted(async () => {
  isLoading.value = true;
  getCurrentId();
  await getTemplate();
  setMetaData();
  await setExperiment();
  getExperimentTitle();
  getExperimentDescription();
  getExperimentContributions();
  getExperimentTags();
  initializeForm();
  isLoading.value = false;
});
</script>

<style lang="scss" scoped>
@use "../../styles/abstracts/mixins" as *;

.buildFromStarters {
  header > div {
    display: flex;
    align-items: flex-start;
    width: 100%;

    > button {
      margin-top: 1.2rem;
      margin-left: auto;
    }

    .inputWrapper {
      display: flex;
      align-items: center;
      width: 100%;

      input {
        flex: 0 1 auto;
        margin-right: auto;
        padding: 0.5em;
        width: calc(100% - 16rem);

        background-color: var(--form-input-background);
        border: 0.1rem solid var(--form-input-border);
        border-radius: var(--border-radius-m);

        color: var(--text-color);
        font-family: var(--body-font);
        font-size: 2.1rem;

        &:focus {
          outline: 2px solid var(--form-input-focus);
        }
      }

      button {
        margin-left: var(--space-small);
      }
    }
  }

  &__intro {
    max-width: 70ch;

    color: var(--text-color-dim);
    font-size: 2rem;

    span {
      color: var(--text-color);
    }
  }

  > section + section {
    margin-top: var(--space-large);
  }

  &__meta {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: var(--space-medium);
    margin: var(--space-medium) 0;
    padding: var(--space-small);

    background-color: var(--section-background);
    border-radius: var(--border-radius-m);
  }

  &__description {
    button {
      margin-top: var(--space-small);
    }

    textarea {
      height: 16rem;
    }
  }

  &__view {
    font-size: 1.8rem;
    font-weight: 500;
  }
  .experimentSave {
    display: flex;
    justify-content: center;
  }

  .experimentWorkflow {
    // margin-right: auto;
    // margin-left: auto;
    // max-width: 100%;
    // width: 50rem;
    // display: grid;
    // grid-template-columns: repeat(3, 1fr);
    // gap: var(--space-medium);
    display: flex;
    flex-direction: column;
    gap: var(--space-large);

    > div {
      position: relative;
    }

    h3 {
      display: flex;
      gap: 0.6rem;

      span,
      svg {
        height: 1.8rem;
      }
    }
  }

  .experimentStreamWrapper {
    position: relative;

    padding-bottom: 1rem;

    background-color: var(--section-background);
    border: 0.1rem solid var(--grey-400);
    border-radius: var(--border-radius-m);

    .experimentStreamActions {
      position: absolute;
      top: var(--space-small);
      right: var(--space-small);

      display: flex;
      gap: var(--space-small);
    }
  }

  .experimentStream {
    position: relative;

    // display: flex;
    // align-items: flex-start;
    min-height: 30rem;
    overflow-x: auto;
    padding: var(--space-large) var(--space-large) 7.2rem;

    &__draggable {
      // This is the Vue.Draggable wrapper
      position: relative;

      display: flex;
      align-items: flex-start;
      // overflow-x: auto;
      // padding: var(--space-large) var(--space-large) 7.2rem;
    }

    // &__block {
    // margin-top: var(--space-small);
    // margin-bottom: var(--space-medium);
    // width: 40rem;

    .experimentStreamSettings {
      position: absolute;
      top: 0;
      right: var(--space-small);
      z-index: 2;

      height: calc(100% - var(--space-small));
      width: 40rem;

      background-color: white;
      border-radius: 0 0 var(--border-radius-m) var(--border-radius-m);
      // box-shadow: var(--box-shadow-diffuse);

      transition: all 0.2s ease-in-out;

      &--hidden {
        pointer-events: none;

        opacity: 0;
        transform: translateY(-110%);
      }

      &::after {
        @include shadow;

        border-radius: 0 0 var(--border-radius-m) var(--border-radius-m);
      }

      > button {
        position: absolute;
        top: 0.6rem;
        right: 0.6rem;

        background-color: transparent;
      }

      form {
        max-height: 100%;
        overflow-y: auto;
        padding: var(--space-small);
      }
    }

    .activityWrapper {
      flex: 0 0 auto;
      padding-right: var(--space-large);
      width: calc(40rem + var(--space-large));

      &:hover {
        .activitySettings__add,
        .activitySettings__remove {
          opacity: 1;

          pointer-events: all;
        }
      }
    }

    .activitySettings {
      position: relative;

      // background-color: var(--section-background);
      background-color: white;
      border: 0.1rem solid var(--grey-400);
      border-radius: var(--border-radius-m);

      &--empty {
        display: block;
        padding: var(--space-small);
        width: 100%;

        // background-color: var(--section-background);
        background-color: white;
        border-style: dashed;
        // border-radius: var(--border-radius-s);
        cursor: pointer;

        color: var(--text-color);
        font-size: 1.6rem;
        text-align: left;

        span {
          color: var(--pink-500);
        }

        &:hover {
          span {
            text-decoration: underline;
          }
        }
      }

      &__header {
        padding: var(--space-small);

        cursor: pointer;
        list-style: none;
      }

      // &__title {
      //   margin-top: 0;
      //   margin-bottom: 0;

      //   font-family: var(--monospace-font);
      // }

      &__chevron {
        position: absolute;
        top: var(--space-small);
        right: var(--space-small);

        display: block;
        height: 2.4rem;

        transform: rotate(-90deg);
        transform-origin: center center;
        transition: transform 0.3s ease-in-out;

        svg {
          height: 2.4rem;
        }
      }

      &__add {
        position: absolute;
        top: 5.2rem;
        z-index: 3;

        display: grid;
        place-content: center;
        padding: 0;
        height: 2.2rem;
        width: 2.2rem;

        background-color: var(--grey-300);
        border: 0.1rem solid var(--grey-400);
        border-radius: 50%;
        cursor: pointer;
        opacity: 0;

        color: var(--text-color-bright);

        pointer-events: none;

        // transform: translateX(-50%);
        transition: all 0.1s ease-in-out;

        &--before {
          left: -1.1rem;
          // transform: translateY(calc(-100% + 1rem));
        }

        &--after {
          left: calc(100% + var(--space-medium));
          // top: 100%;
          transform: translateX(-50%);
        }

        svg {
          height: 1.8rem;
        }
      }

      &__remove {
        position: absolute;
        top: 100%;
        left: 50%;
        z-index: 3;

        opacity: 0;

        pointer-events: none;
        transform: translate(-50%, -25%);
        transition: all 0.1s ease-in-out;
      }

      &[open] {
        .activitySettings__chevron {
          transform: rotate(0);
        }
      }
    }
    // }

    .configurationFields {
      padding: var(--space-small);

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);

      :deep(> li + li) {
        margin-top: var(--space-medium);
      }
    }
  }

  .experimentSave {
    display: flex;
    gap: var(--space-small);
    margin-top: var(--space-medium);
  }

  .experimentPreview {
    > div {
      margin-top: var(--space-medium);

      background-color: var(--section-background);
      border-radius: var(--border-radius-m);
    }
  }
}
</style>
