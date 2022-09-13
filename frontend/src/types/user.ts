export interface User {
  profile: UserProfile;
  orgs: Organization[];
}

export interface UserProfile {
  email: string;
  username: string;
}

export interface Organization {
  id: string;
  name: string;
  created_date: Date | string;
}

// export interface UserJsonResponse {
//   // Fake data from https://jsonplaceholder.typicode.com/users/1
//   // to simulate an API call for now
//   id: number;
//   name: string;
//   username: string;
//   email: string;
//   address: {
//     street: string;
//     suite: string;
//     city: string;
//     zipcode: string;
//     geo: {
//       lat: string;
//       lng: string;
//     };
//   };
//   phone: string;
//   website: string;
//   company: {
//     name: string;
//     catchPhrase: string;
//     bs: string;
//   };
// }
