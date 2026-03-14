import { PreferencesPage } from "@/containers/PreferencesPage";
import { getFrontendBoundaryResource, getPreferencesResource } from "@/lib/api/client";

export const dynamic = "force-dynamic";

export default async function PreferencesRoute(): Promise<JSX.Element> {
  const [result, boundaryResult] = await Promise.all([
    getPreferencesResource(),
    getFrontendBoundaryResource()
  ]);
  return <PreferencesPage result={result} boundaryResult={boundaryResult} />;
}
