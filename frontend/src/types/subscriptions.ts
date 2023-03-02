export interface Subscription {
  org_id: string | null;
  subscription: SubscriptionDetail | null;
  plan: SubscriptionPlan;
  state?: string;
}

interface SubscriptionDetail {
  id: string;
}

interface SubscriptionPlan {
  name: string;
  remaining: {
    [key: string]: number;
  };
}

export interface RemainingForUi {
  [key: string]: string;
}
