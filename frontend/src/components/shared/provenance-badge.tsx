import { Badge } from "@/components/ui/badge";
import type { DataProvenance } from "@/types/ventureboard";

const PROVENANCE_CONFIG: Record<
  DataProvenance,
  { label: string; variant: "default" | "primary" | "positive" | "warning" | "outline" }
> = {
  user_input: { label: "User Input", variant: "outline" },
  calculated: { label: "Calculated", variant: "primary" },
  estimated: { label: "Assumed / Est.", variant: "warning" },
  user_override: { label: "Sensitivity Override", variant: "primary" },
  external_source: { label: "Verified Source", variant: "positive" },
  demo_data: { label: "Demo Dataset", variant: "warning" },
};

export function ProvenanceBadge({
  source,
  className,
}: {
  source: DataProvenance;
  className?: string;
}) {
  const cfg = PROVENANCE_CONFIG[source] ?? PROVENANCE_CONFIG.calculated;
  return (
    <Badge variant={cfg.variant} className={className}>
      {cfg.label}
    </Badge>
  );
}
