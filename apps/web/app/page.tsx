import { DashboardOverviewPage } from "@/containers/DashboardOverviewPage";
import {
  getInsightsOverviewResource,
  getJobsListResource,
  getNotificationCenterResource
} from "@/lib/api/client";

export const dynamic = "force-dynamic";

export default async function HomePage(): Promise<JSX.Element> {
  const [jobsResult, notificationsResult, insightsResult] = await Promise.all([
    getJobsListResource(),
    getNotificationCenterResource(),
    getInsightsOverviewResource()
  ]);

  return (
    <DashboardOverviewPage
      jobsResult={jobsResult}
      notificationsResult={notificationsResult}
      insightsResult={insightsResult}
    />
  );
}
