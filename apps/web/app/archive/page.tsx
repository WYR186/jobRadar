import { ArchivePage } from "@/containers/ArchivePage";
import { getExportArchiveCenterResource } from "@/lib/api/client";

export const dynamic = "force-dynamic";

export default async function ArchiveRoute(): Promise<JSX.Element> {
  const result = await getExportArchiveCenterResource();
  return <ArchivePage result={result} />;
}
