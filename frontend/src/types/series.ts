export interface SeriesContributionsForRadarDataset {
  data: number[];
}

export interface SeriesContributionsForRadar {
  labels: string[];
  datasets: SeriesContributionsForRadarDataset[];
  state?: string;
}

export interface SeriesContributionsForTimelineDataset {
  label: string;
  backgroundColor: string;
  borderColor: string;
  pointRadius: number;
  pointHoverRadius: number;
  data: number[];
}

export interface SeriesContributionsForTimeline {
  labels: string[];
  datasets: SeriesContributionsForTimelineDataset[];
  state?: string;
}

export interface SeriesExecutionsForMatrixPayload {
  [key: string]: {
    deviated: number;
    failed: number;
    completed: number;
    interrupted: number;
    aborted: number;
    total: number;
  };
}

export interface SeriesExecutionsForMatrixDay {
  dayinweek: string;
  date: string;
  total: number;
}

export interface SeriesExecutionsForMatrixWeek {
  days: SeriesExecutionsForMatrixDay[];
  month: string;
}

export interface SeriesExecutionsForMatrixDataset {
  weeks: SeriesExecutionsForMatrixWeek[];
  max: number;
}

export interface SeriesExecutionsForMatrix {
  data: SeriesExecutionsForMatrixDataset;
  state?: string;
}

export interface SeriesContributionsForExecutionsPayload {
  experiments: {
    [key: string]: {
      c: {
        [key: string]: string;
      };
      x: Array<[string, string]>;
    };
  };
}

export interface SeriesExecutionsPerExperimentDataset {
  name: string;
  data: number[];
  kind?: string;
  loc?: string;
  stack: string;
}

export interface SeriesExecutionsPerExperiment {
  labels: string[];
  datasets: SeriesExecutionsPerExperimentDataset[];
  state?: string;
}
