export interface Execution {
  id: string;
  experimentId?: string;
  experimentName?: string;
  createdAt: Date | string;
  result: string;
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
