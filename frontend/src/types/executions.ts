export interface Execution {
  id: string;
  org_id: string;
  experiment_id?: string;
  plan_id?: string;
  created_date: Date | string;
  result: ExecutionResult;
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
