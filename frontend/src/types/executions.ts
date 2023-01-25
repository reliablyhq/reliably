import type { Experiment } from "./experiments";

export interface Execution {
  id: string;
  org_id: string;
  experiment_id?: string;
  plan_id?: string;
  created_date: Date | string;
  user_state: {
    current: string;
    duration?: number;
    finished_on?: number;
    status?: string;
    deviated?: boolean;
  };
  result: ExecutionResult;
  experiment: Experiment;
}

export interface ExecutionResult {
  deviated: boolean;
  status: string;
  [key: string]: any;
}

export interface ExecutionsApiJsonResponse {
  items: Execution[];
  count: number;
}

export interface ExecutionsPage {
  page: number;
  executions: Execution[];
  total: number;
  isReady: boolean;
}

export interface ExecutionTimelineEvent {
  title: string;
  subtitle?: string;
  type: string;
  date: string;
  content?: string | string[];
  tolerance_met?: boolean;
  status?: string;
  steady_state_met?: boolean;
  execution_status?: "deviated" | "completed" | "interrupted" | "aborted" | "";
}
