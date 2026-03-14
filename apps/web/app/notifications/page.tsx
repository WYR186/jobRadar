import { NotificationsPage } from "@/containers/NotificationsPage";
import { getNotificationCenterResource } from "@/lib/api/client";

export const dynamic = "force-dynamic";

export default async function NotificationsRoute(): Promise<JSX.Element> {
  const result = await getNotificationCenterResource();
  return <NotificationsPage result={result} />;
}
