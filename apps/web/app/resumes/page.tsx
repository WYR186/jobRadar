import { ResumeManagerPage } from "@/containers/ResumeManagerPage";
import { getResumesResource } from "@/lib/api/client";

export const dynamic = "force-dynamic";

export default async function ResumesRoute(): Promise<JSX.Element> {
  const result = await getResumesResource();
  return <ResumeManagerPage result={result} />;
}
