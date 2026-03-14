import { notFound } from "next/navigation";
import { JobDetailPage } from "@/containers/JobDetailPage";
import { getJobDetailResource } from "@/lib/api/client";

interface JobDetailRouteProps {
  params: {
    id: string;
  };
}

export const dynamic = "force-dynamic";

export default async function JobDetailRoute({ params }: JobDetailRouteProps): Promise<JSX.Element> {
  const result = await getJobDetailResource(params.id);

  if (!result.ok && result.status === 404) {
    notFound();
  }

  return <JobDetailPage result={result} />;
}
