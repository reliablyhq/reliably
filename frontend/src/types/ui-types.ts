export interface PageHeaderAction {
  label: string;
  to?: string;
  method?: string;
  buttonClass?: string;
}

export interface NavLink {
  path: string;
  label: string;
}

interface RadarChartDataSet {
  label: string;
  backgroundColor: string;
  borderColor: string;
  pointBackgroundColor: string;
  pointBorderColor: string;
  pointHoverBackgroundColor: string;
  pointHoverBorderColor: string;
  data: number[];
}

export interface RadarChartData {
  labels: string[];
  datasets: RadarChartDataSet[];
}

interface PieChartDataSet {
  backgroundColor: string[];
  data: number[];
}

interface LineChartDataSet {
  label: string;
  backgroundColor: string;
  data: number[];
}

export interface PieChartData {
  labels: string[];
  datasets: PieChartDataSet[];
}

export interface SharedChartOptions {
  responsive: boolean;
  maintainAspectRatio: boolean;
}

interface StackBarsChartDataSet {
  label: string;
  // name: string;
  // kind: string;
  // loc: string;
  // stack: string;

  backgroundColor?: string | string[];
  // borderColor: string;
  // pointBackgroundColor: string;
  // pointBorderColor: string;
  // pointHoverBackgroundColor: string;
  // pointHoverBorderColor: string;
  data: number[];
}

export interface StackBarsChartData {
  labels: string[];
  datasets: StackBarsChartDataSet[];
}

export interface DashboardNumber {
  legend: string;
  value: string;
}

export interface Repository {
  organization: string;
  repository: string;
}

export interface Notification {
  id?: string;
  title: string;
  message: string;
  type?: string | null;
  autoClose?: boolean;
  hide?: boolean;
  createdAt?: Date | string;
}

export interface ExperimentStarter {
  title: string;
  description: string;
  tags: string[];
  url: string;
  color?: "pink" | "yellow" | "darkBlue" | "k8sBlue";
  icon?: string;
}

export interface IntegrationDescription {
  title: string;
  description: string;
  type: string;
  url: string;
  icon?: string;
  alpha?: boolean;
}

export interface ChatGptExtension {
  name: "chatgpt";
  messages: ChatGptMessage[];
  results: ChatGptResult[];
}

interface ChatGptMessage {
  role: string;
  content: string;
}

interface ChatGptResult {
  id: string;
  model: string;
  object: string;
  created: number;
  choices: ChatGptResultChoice[];
  usage: ChatGptUsage;
}

interface ChatGptResultChoice {
  index: string;
  message: ChatGptMessage;
  finish_reason: string;
}

interface ChatGptUsage {
  prompt_tokens: number;
  completion_tokens: number;
  total_tokens: number;
}
