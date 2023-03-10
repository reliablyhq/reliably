import { test } from "uvu";
import * as assert from "uvu/assert";

import { handleError403 } from "../src/utils/user";

import type { User } from "@/types/user";

const testUser: User = {
  profile: {
    username: "mperrien",
    email: "marc.perrien@gmail.com",
    id: "4323a371-68e7-4ea8-8716-ed3acfa0205d",
    picture: "https://avatars.githubusercontent.com/u/348229?v=4",
  },
  orgs: [
    {
      id: "8f67bb6a-4944-40af-80b0-921023467cdc",
      name: "Lawouach",
      created_date: "2022-09-17T21:23:18.529425+00:00",
    },
    {
      id: "fe9637b2-1507-4543-b662-fea252d1ccb5",
      name: "mperrien",
      created_date: "2022-09-19T08:40:12.206298+00:00",
    },
  ],
};

const orginalLog = console.log;
let consoleOutput: any[] = [];
function mockedLog(output: any) {
  consoleOutput.push(output);
}
function mockedOrganizationName(string: string) {
  return "OrganizationName";
}

test.before.each(() => {
  console.log = mockedLog;
});

test.after.each(() => {
  console.log = orginalLog;
});

test("403 error handling triggers a console.log", () => {
  const expected: string =
    "User got a 403 error from organization [unknown] (id: 1)";
  handleError403("1");
  const x: string = consoleOutput[0] as unknown as string;
  assert.equal(x, expected);
});

test.run();
