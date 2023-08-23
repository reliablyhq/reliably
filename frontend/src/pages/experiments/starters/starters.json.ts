// export async function get({ params, request }) {
export function get() {
  const activities = Object.values(import.meta.glob("./*.md", { eager: true }));
  const activitiesArr: { [key: string]: string }[] = [];
  activities.forEach((a) => {
    const ac = a as any;
    const moduleArr = ac.frontmatter.module.split(".");
    activitiesArr.push({
      name: ac.frontmatter.name,
      target: moduleArr[0],
      category: moduleArr[1],
      type: moduleArr[2],
    });
  });
  return {
    body: JSON.stringify({
      activities: activitiesArr,
    }),
  };
}
