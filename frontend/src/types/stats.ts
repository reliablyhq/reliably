type StoreState = "empty" | "loading" | "ready" | "error";

interface ExecutionsStats {
  day: number | null;
  week: number | null;
  month: number | null;
}

export interface StatsApiJsonResponse {
  experiments: number | null;
  executions: ExecutionsStats | null;
  objectives: number | null;
  id: string;
}

export interface Stats {
  experiments: number | null;
  executions: ExecutionsStats | null;
  objectives: number | null;
  state: StoreState;
}
