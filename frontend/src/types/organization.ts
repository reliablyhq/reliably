export interface OrganizationUser {
  username: string;
  email: string | null;
  id: string;
  created_date: string;
}

export interface OrganizationUsersPayload {
  count: number;
  items: OrganizationUser[];
}

export interface OrganizationUsers {
  users: OrganizationUser[];
  state: string;
}
