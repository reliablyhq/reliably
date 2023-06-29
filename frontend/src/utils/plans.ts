import type { Plan } from "@/types/plans";

import dayjs from "dayjs";
import customParseFormat from "dayjs/plugin/customParseFormat";
import { Cron } from "croner";
import { humanReadableTime } from "@/utils/strings";

export function getPlanLastRun(plan: Plan): string | null {
  if (
    plan.last_executions_info === undefined ||
    plan.last_executions_info === null
  ) {
    return null;
  } else {
    const i = plan.last_executions_info!;
    if (i.running !== null) {
      return humanReadableTime(i.running.timestamp, "shortest");
    } else if (i.terminated !== null) {
      return humanReadableTime(i.terminated.timestamp, "shortest");
    } else {
      return null;
    }
  }
}

export function getPlanNextRun(
  schedule:
    | {
        type: string;
        pattern?: string;
        via_agent?: boolean;
      }
    | undefined,
  prev: string | null
): string | null {
  if (schedule === undefined || schedule.type === "now") {
    return null;
  } else if (schedule.type === "cron") {
    const pattern = schedule.pattern;
    if (pattern === undefined) {
      return null;
    } else if (prev !== null) {
      dayjs.extend(customParseFormat);
      const next = Cron(schedule.pattern!).nextRun(
        dayjs(prev, "DD-MM-YYYY H:mm:ss").toDate()
      );
      return next !== null ? humanReadableTime(next, "shortest") : null;
    } else {
      const next = Cron(schedule.pattern!).nextRun();
      return next !== null ? humanReadableTime(next, "shortest") : null;
    }
  } else {
    return null;
  }
}
