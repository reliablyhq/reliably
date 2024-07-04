export interface SnapshotsApiJsonResponse {
    items: Snapshot[];
    count: number;
}
  
export interface SnapshotsSummaryApiJsonResponse {
    items: SnapshotSummary[];
    count: number;
}

export interface Snapshot {
    created_date: string;
    created_by?: string;
    id: string;
    org_id: string;
}


export interface SnapshotSummary {
    created_date: string;
    created_by?: string;
    id: string;
    org_id: string;
}

export interface SnapshotsPage {
    page: number;
    experiments: SnapshotSummary[];
    total: number;
    isReady: boolean;
}
