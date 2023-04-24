<template>
  <div class="executionTimeline">
    <ol class="executionTimeline__events list-reset">
      <TimelineEvent
        v-for="(event, index) in timeline"
        :key="index"
        :event="event"
        :isOdd="(index + 1) % 2 === 1"
      />
    </ol>
  </div>
</template>

<script setup lang="ts">
import { toRefs, ref, onMounted } from "vue";

import TimelineEvent from "@/components/executions/ExecutionTimelineEvent.vue";
import type { Execution, ExecutionTimelineEvent } from "@/types/executions";
import type { ReliablySafeguard } from "@/types/experiments";

const props = defineProps<{
  execution: Execution;
  probes: { type: string; probes: ReliablySafeguard[] } | null;
}>();
const { execution, probes } = toRefs(props);

const timeline = ref<ExecutionTimelineEvent[]>([]);

const hasMethod = ref<boolean>(false);
const hasMethodEnded = ref<boolean>(false);

const sortEventsByDate = (
  a: ExecutionTimelineEvent,
  b: ExecutionTimelineEvent
): number => {
  let dateA = new Date(a.date);
  let dateB = new Date(b.date);
  return dateA.valueOf() - dateB.valueOf();
};

function isPause(event: any): boolean {
  return event.activity.provider.module === "chaosreliably.activities.pauses";
}

function pauseTriggeredBy(event: any): string {
  if (isPause(event) && event.activity.provider.arguments.username) {
    if (event.activity.provider.arguments.username !== "") {
      return `by ${event.activity.provider.arguments.username}`;
    } else {
      return "";
    }
  } else {
    return "";
  }
}

const buildTimeline = () => {
  // Experiment Start
  let start: ExecutionTimelineEvent = {
    title: "Experiment Starts",
    date: execution.value.result.start,
    type: "experiment",
  };
  timeline.value.push(start);
  if (probes.value !== null && probes.value.type === "prechecks") {
    const p: ReliablySafeguard = probes.value.probes[0];
    const event: ExecutionTimelineEvent = {
      title: "Execution Interrupted",
      subtitle: "Precheck integration",
      type: "safeguard-precheck",
      date: `${p.end}`,
      details: p,
    };
    timeline.value.push(event);
  }
  if (execution.value.result.steady_states.before !== null) {
    let ssBefore = execution.value.result.steady_states.before.probes;
    if (ssBefore !== undefined && ssBefore.length) {
      let ssBeforeEvents: ExecutionTimelineEvent[] = [];
      ssBefore.forEach((probe: any) => {
        if (isPause(probe)) {
          ssBeforeEvents.push({
            title: probe.activity.name,
            subtitle: `Experiment paused ${pauseTriggeredBy(probe)}`,
            type: "pause",
            date: probe.start,
          });
          ssBeforeEvents.push({
            title: probe.activity.name,
            subtitle: `Experiment resumed after ${Math.floor(
              probe.duration
            )} seconds`,
            type: "pause",
            date: probe.end,
            details: probe,
            details_type: "pause",
          });
        } else {
          ssBeforeEvents.push({
            title: probe.activity.name,
            subtitle: "Probe starts",
            type: "probe",
            date: probe.start,
          });
          ssBeforeEvents.push({
            title: probe.activity.name,
            subtitle: "Probe ends",
            type: "probe",
            date: probe.end,
            tolerance_met: probe.tolerance_met,
            status: probe.status,
            details: probe,
            details_type: "probe",
          });
        }
      });
      ssBeforeEvents.sort((a, b) => {
        return sortEventsByDate(a, b);
      });
      let start = ssBeforeEvents[0].date;
      let end = ssBeforeEvents[ssBeforeEvents.length - 1].date;
      ssBeforeEvents.unshift({
        title: "Starting Steady States (Before Experiment) Probes",
        subtitle: "Info",
        date: start,
        type: "info",
      });
      ssBeforeEvents.push({
        title: "Steady States (Before Experiment) Probes Ended",
        subtitle: "Info",
        date: end,
        type: "info",
        steady_state_met:
          execution.value.result.steady_states.before.steady_state_met,
      });
      timeline.value.push(...ssBeforeEvents);
    }
  }
  let run = execution.value.result.run;
  let runEvents: ExecutionTimelineEvent[] = [];
  if (run.length) {
    hasMethod.value = true;
    run.forEach((r: any) => {
      if (isPause(r)) {
        runEvents.push({
          title: r.activity.name,
          subtitle: `Experiment paused ${pauseTriggeredBy(r)}`,
          type: "pause",
          date: r.start,
        });
        runEvents.push({
          title: r.activity.name,
          subtitle: `Experiment resumed after ${Math.floor(
            r.duration
          )} seconds`,
          type: "pause",
          date: r.end,
          details: r,
          details_type: "pause",
        });
      } else {
        let type: string = r.activity.type;
        runEvents.push({
          title: r.activity.name,
          subtitle: `${type} starts`,
          type: type,
          date: r.start,
        });
        runEvents.push({
          title: r.activity.name,
          subtitle: `${type} ends`,
          type: type,
          date: r.end,
          details: r,
          details_type: "run",
        });
      }
    });
  }
  let ssDuring = execution.value.result.steady_states.during.probes;
  let ssDuringEvents: ExecutionTimelineEvent[] = [];
  if (ssDuring !== undefined && ssDuring.length) {
    ssDuring.forEach((probe: any) => {
      if (isPause(probe)) {
        ssDuringEvents.push({
          title: probe.activity.name,
          subtitle: `Experiment paused ${pauseTriggeredBy(probe)}`,
          type: "pause",
          date: probe.start,
        });
        ssDuringEvents.push({
          title: probe.activity.name,
          subtitle: `Experiment resumed after ${Math.floor(
            probe.duration
          )} seconds`,
          type: "pause",
          date: probe.end,
          details: probe,
          details_type: "pause",
        });
      } else {
        ssDuringEvents.push({
          title: probe.activity.name,
          subtitle: "Probe starts",
          type: "probe",
          date: probe.start,
        });
        ssDuringEvents.push({
          title: probe.activity.name,
          subtitle: "Probe ends",
          type: "probe",
          date: probe.end,
          tolerance_met: probe.tolerance_met,
          status: probe.status,
          details: probe,
          details_type: "probe",
        });
      }
    });
    ssDuringEvents.sort((a, b) => {
      return sortEventsByDate(a, b);
    });
    let start = ssDuringEvents[0].date;
    let end = ssDuringEvents[ssDuringEvents.length - 1].date;
    ssDuringEvents.unshift({
      title: "Starting Steady States (During Experiment) Probes",
      subtitle: "Info",
      date: start,
      type: "info",
    });
    ssDuringEvents.push({
      title: "Steady States (During Experiment) Probes Ended",
      subtitle: "Info",
      date: end,
      type: "info",
      steady_state_met:
        execution.value.result.steady_states.during.steady_state_met,
    });
  }
  let execEvents: ExecutionTimelineEvent[] = runEvents.concat(ssDuringEvents);
  if (execEvents.length) {
    execEvents.sort((a, b) => {
      return sortEventsByDate(a, b);
    });
    let start = execEvents[0].date;
    execEvents.unshift({
      title: "Starting Method",
      subtitle: "Info",
      date: start,
      type: "info",
    });
    timeline.value.push(...execEvents);
  }
  if (execution.value.result.steady_states.after !== null) {
    // Now we're certain the method has ended
    if (hasMethod.value) {
      let methodEnd = execEvents[execEvents.length - 1].date;
      timeline.value.push({
        title: "Method Ended",
        subtitle: "Info",
        date: methodEnd,
        type: "info",
      });
      hasMethodEnded.value = true;
    }

    let ssAfter = execution.value.result.steady_states.after.probes;
    if (ssAfter !== undefined && ssAfter.length) {
      let ssAfterEvents: ExecutionTimelineEvent[] = [];
      ssAfter.forEach((probe: any) => {
        if (isPause(probe)) {
          ssAfterEvents.push({
            title: probe.activity.name,
            subtitle: `Experiment paused ${pauseTriggeredBy(probe)}`,
            type: "pause",
            date: probe.start,
          });
          ssAfterEvents.push({
            title: probe.activity.name,
            subtitle: `Experiment resumed after ${Math.floor(
              probe.duration
            )} seconds`,
            type: "pause",
            date: probe.end,
            details: probe,
            details_type: "pause",
          });
        } else {
          ssAfterEvents.push({
            title: probe.activity.name,
            subtitle: "Probe starts",
            type: "probe",
            date: probe.start,
          });
          ssAfterEvents.push({
            title: probe.activity.name,
            subtitle: "Probe ends",
            type: "probe",
            date: probe.end,
            tolerance_met: probe.tolerance_met,
            status: probe.status,
            details: probe,
            details_type: "probe",
          });
        }
      });
      ssAfterEvents.sort((a, b) => {
        return sortEventsByDate(a, b);
      });
      let start = ssAfterEvents[0].date;
      let end = ssAfterEvents[ssAfterEvents.length - 1].date;
      ssAfterEvents.unshift({
        title: "Starting Steady States (After Execution) Probes",
        subtitle: "Info",
        date: start,
        type: "info",
      });
      ssAfterEvents.push({
        title: "Steady States (After Execution) Probes Ended",
        subtitle: "Info",
        date: end,
        type: "info",
        steady_state_met:
          execution.value.result.steady_states.after.steady_state_met,
      });
      timeline.value.push(...ssAfterEvents);
    }
  }
  if (probes.value !== null && probes.value.type === "safeguards") {
    const p: ReliablySafeguard = probes.value.probes[0];
    const event: ExecutionTimelineEvent = {
      title: "Execution Interrupted",
      subtitle: "Safeguards integration",
      type: "safeguard-precheck",
      date: `${p.end}`,
      details: p,
    };
    timeline.value.push(event);
  }
  let rollbacks = execution.value.result.rollbacks;
  if (rollbacks !== undefined && rollbacks.length) {
    // If there was no SSH after, now we're certain the method has ended
    if (hasMethod.value && hasMethodEnded.value === false) {
      let methodEnd = execEvents[execEvents.length - 1].date;
      timeline.value.push({
        title: "Method Ended",
        subtitle: "Info",
        date: methodEnd,
        type: "info",
      });
      hasMethodEnded.value = true;
    }

    let rollbacksEvents: ExecutionTimelineEvent[] = [];
    rollbacks.forEach((rollback: any) => {
      if (isPause(rollback)) {
        rollbacksEvents.push({
          title: rollback.activity.name,
          subtitle: `Experiment paused ${pauseTriggeredBy(rollback)}`,
          type: "pause",
          date: rollback.start,
        });
        rollbacksEvents.push({
          title: rollback.activity.name,
          subtitle: `Experiment resumed after ${Math.floor(
            rollback.duration
          )}s`,
          type: "pause",
          date: rollback.end,
          details: rollback,
          details_type: "pause",
        });
      } else {
        rollbacksEvents.push({
          title: rollback.activity.name,
          subtitle: "Rollback starts",
          type: "rollback",
          date: rollback.start,
        });
        rollbacksEvents.push({
          title: rollback.activity.name,
          subtitle: "Rollback ends",
          type: "rollback",
          date: rollback.end,
          status: rollback.status,
          details: rollback,
          details_type: "rollback",
        });
      }
    });
    rollbacksEvents.sort((a, b) => {
      return sortEventsByDate(a, b);
    });
    let start = rollbacksEvents[0].date;
    let end = rollbacksEvents[rollbacksEvents.length - 1].date;
    rollbacksEvents.unshift({
      title: "Starting Rollbacks",
      subtitle: "Info",
      date: start,
      type: "info",
    });
    rollbacksEvents.push({
      title: "Rollbacks Ended",
      subtitle: "Info",
      date: end,
      type: "info",
    });
    timeline.value.push(...rollbacksEvents);
  }

  // If there was no SSH after nor rollbacks,
  //now we're certain the method has ended
  if (hasMethodEnded.value === false) {
    let methodEnd = execEvents[execEvents.length - 1].date;
    timeline.value.push({
      title: "Method Ended",
      subtitle: "Info",
      date: methodEnd,
      type: "info",
    });
  }

  // Experiment Ends
  if (execution.value.user_state.current === "finished") {
    let status: "deviated" | "completed" | "interrupted" | "aborted" | "" = "";
    if (execution.value.result.deviated) {
      status = "deviated";
    } else if (
      ["aborted", "interrupted", "completed"].includes(
        execution.value.result.status
      )
    ) {
      status = execution.value.result.status as unknown as
        | "completed"
        | "interrupted"
        | "aborted"
        | "";
    }
    let end: ExecutionTimelineEvent = {
      title: "Experiment Ends",
      date: execution.value.result.end,
      type: "experiment",
      execution_status: status,
    };
    timeline.value.push(end);
  } else {
    let running: ExecutionTimelineEvent = {
      title: "Running",
      date: "",
      type: "experiment",
      execution_status: "running",
    };
    timeline.value.push(running);
  }
};

onMounted(async () => {
  await buildTimeline();
});
</script>

<style lang="scss" scoped>
.executionTimeline {
  &__events {
    position: relative;

    &::before {
      content: "";

      position: absolute;
      top: 0;
      left: 2.2rem;

      display: block;
      height: 100%;
      width: 0.2rem;

      background-color: var(--grey-200);

      @media (min-width: 44rem) {
        left: calc(50% - 0.1rem);
      }
    }
  }
}
</style>
