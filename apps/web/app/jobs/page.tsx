import { JobsListPage } from "@/containers/JobsListPage";
import { getJobsListResource, getNotificationCenterResource } from "@/lib/api/client";

export const dynamic = "force-dynamic";

export default async function JobsPage(): Promise<JSX.Element> {
  const [result, notificationsResult] = await Promise.all([
    getJobsListResource(),
    getNotificationCenterResource()
  ]);
  return <JobsListPage result={result} notificationsResult={notificationsResult} />;
}
