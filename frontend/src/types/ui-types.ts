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

export interface DashboardNumber {
  legend: string;
  value: string;
}

export interface Repository {
  organization: string;
  repository: string;
}
