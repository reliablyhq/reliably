export type User = {
  id: string;
  email: string;
  username: string;
  workspace: string;
};

export interface UserJsonResponse {
  // Fake data from https://jsonplaceholder.typicode.com/users/1
  // to simulate an API call for now
  id: number;
  name: string;
  username: string;
  email: string;
  address: {
    street: string;
    suite: string;
    city: string;
    zipcode: string;
    geo: {
      lat: string;
      lng: string;
    };
  };
  phone: string;
  website: string;
  company: {
    name: string;
    catchPhrase: string;
    bs: string;
  };
}
