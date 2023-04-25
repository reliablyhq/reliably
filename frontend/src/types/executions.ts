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

export interface AwsXrayItem {
  id: string;
  name: string;
  aws?: AwsXrayInfo;
  http?: AwsXrayHttp;
  cause?: AwsXrayCause;
  error?: boolean;
  fault?: boolean;
  end_time: number;
  inferred?: boolean;
  metadata?: AwsXrayMetadata;
  namespace?: string;
  parent_id?: string;
  throttle: boolean;
  trace_id: string;
  start_time: number;
  subsegments?: AwsXrayItem[];
}

interface AwsXrayInfo {
  xray: {
    sdk: string;
    sdk_version: string;
    auto_instrumentation: boolean;
  };
}

interface AwsXrayHttp {
  request: AwsXrayHttpRequest;
  response: AwsXrayHttpResponse;
}

interface AwsXrayHttpRequest {
  url: string;
  method: string;
  client_ip: string;
  user_agent: string;
}

interface AwsXrayHttpResponse {
  content_length: number;
}

interface AwsXrayCause {
  exceptions: AwsXrayException[];
}

interface AwsXrayException {
  id: string;
  type: string;
  cause?: string;
  stack: AwsXrayStackItem[];
  message: string;
}

interface AwsXrayStackItem {
  line: number;
  path: string;
  label: string;
}

interface AwsXrayMetadata {
  default: {
    "http.route": string;
    "http.flavor": string;
    "otel.resource.service.name": string;
    "otel.resource.telemetry.sdk.name": string;
    "http.request.header.x_amzn_trace_id": string[];
    "otel.resource.telemetry.sdk.version": string;
    "otel.resource.telemetry.sdk.language": string;
  };
}
