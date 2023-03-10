import { useStore } from "@nanostores/vue";
import { organizationName, updateUserInfo } from "../stores/user";

export async function handleError403(orgId: string) {
  const currentOrganizationName = useStore(organizationName);
  let displayedName: string =
    currentOrganizationName.value === ""
      ? "[unknown]"
      : currentOrganizationName.value;
  await updateUserInfo();
  window.location.replace(`/?origin=403&org_name=${displayedName}`);
}
