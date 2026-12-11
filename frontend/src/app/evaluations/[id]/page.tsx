import { AdaptiveQuestionnaire } from "@/components/evaluations/adaptive-questionnaire";

export default async function EditEvaluationPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return <AdaptiveQuestionnaire startupId={id} />;
}
