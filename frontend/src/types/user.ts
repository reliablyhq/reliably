export interface User {
  profile: UserProfile;
  orgs: Organization[];
}

export type UserProfile = {
  email: string;
  username: string;
  id: string;
};

export interface Organization {
  id: string;
  name: string;
  created_date: Date | string;
}
