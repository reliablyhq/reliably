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
