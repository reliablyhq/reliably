export interface User {
  profile: UserProfile;
  orgs: Organization[];
}

export interface UserApiJson {
  profile: UserProfile;
  openid_profile: OpenIdProfile;
  orgs: Organization[];
}

export type UserProfile = {
  email: string;
  username: string;
  openid_profile: OpenIdProfile;
  id: string;
};

export type OpenIdProfile = {
  sub: string;
  name: string;
  email: string;
  picture: string;
  profile: string;
  website: string;
  preferred_username: string;
};

export interface Organization {
  id: string;
  name: string;
  created_date: Date | string;
}

export interface Token {
  id: string;
  name: string;
  created_date: Date | string;
  token?: string;
}

export interface TokensApiResponse {
  org: Organization;
  tokens: Token[];
}
