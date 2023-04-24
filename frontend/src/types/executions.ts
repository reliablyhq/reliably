import type { ExperimentDefinition } from "./experiments";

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
}

export interface ExecutionResult {
  deviated: boolean;
  status: string;
  experiment: ExperimentDefinition;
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
  id?: string;
  title: string;
  subtitle?: string;
  type: string;
  date: string;
  content?: string | string[];
  tolerance_met?: boolean;
  status?: string;
  steady_state_met?: boolean;
  execution_status?:
    | "running"
    | "deviated"
    | "completed"
    | "interrupted"
    | "aborted"
    | "";
  details?: any;
  details_type?: string;
}

export interface ExecutionDependency {
  name: string;
  version: string;
}
