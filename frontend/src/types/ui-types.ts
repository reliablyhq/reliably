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

// ChartJS Radar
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

// ChartJS Radar
export interface RadarChartData {
  labels: string[];
  datasets: RadarChartDataSet[];
}

// Echarts Radar
export interface EChartRadarData {
  title: {
    text: string;
  };
  legend: {
    data: string[];
  };
  radar: {
    indicator: EChartRadarIndicator[];
  };
  series: EChartRadarSeries[];
}

export interface EChartRadarIndicator {
  name: string;
  max: number;
}

interface EChartRadarSeries {
  name: string;
  type: "radar";
  data: EChartRadarSeriesData[];
}

interface EChartRadarSeriesData {
  value: number[];
  name: string;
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
  autoClose?: boolean;
  hide?: boolean;
  createdAt?: Date | string;
}

export interface ExperimentStarter {
  title: string;
  description: string;
  tags: string[];
  url: string;
  color?: "pink" | "yellow" | "blue";
  icon?: string;
}
