"use client";

import Link from "next/link";
import { useState } from "react";
import { BriefcaseBusiness, FlaskConical, Plus } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { useWorkspace } from "@/components/layout/app-shell";

export function EmptyStartupState({
  title = "Welcome to VentureBoard",
  message = "You haven't evaluated a startup yet. Submit your first business idea to begin.",
}: {
  title?: string;
  message?: string;
}) {
  const { loadDemoStartup, apiError } = useWorkspace();
  const [loadingDemo, setLoadingDemo] = useState(false);

  const handleDemo = async () => {
    setLoadingDemo(true);
    try {
      await loadDemoStartup();
    } finally {
      setLoadingDemo(false);
    }
  };

  return (
    <Card className="border-dashed border-[#CBD5E1] bg-white">
      <CardContent className="flex flex-col items-center justify-center px-6 py-14 text-center">
        <div className="flex h-12 w-12 items-center justify-center rounded-lg border border-[#E2E8F0] bg-[#F8FAFC] text-[#0A66C2]">
          <BriefcaseBusiness className="h-6 w-6" />
        </div>
        <h2 className="mt-4 text-base font-semibold text-[#191919]">{title}</h2>
        <p className="mt-1.5 max-w-md text-xs leading-relaxed text-[#666666]">{message}</p>

        {apiError && (
          <div className="mt-4 max-w-lg rounded-md border border-[#C74747]/30 bg-[#C74747]/10 px-3 py-2 text-xs text-[#C74747]">
            Backend connection note: {apiError}
          </div>
        )}

        <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
          <Link href="/evaluations/new">
            <Button size="lg">
              <Plus className="h-4 w-4" />
              New Evaluation
            </Button>
          </Link>

          <Button
            type="button"
            variant="secondary"
            size="lg"
            onClick={handleDemo}
            disabled={loadingDemo}
          >
            <FlaskConical className="h-4 w-4 text-[#D69E36]" />
            {loadingDemo ? "Loading Demo..." : "Load Isolated INR Demo Case"}
          </Button>
        </div>

        <p className="mt-3 text-[11px] text-[#8C95A3]">
          All evaluations operate in Indian Rupees (₹ / en-IN) using deterministic Python financial
          and economic calculations.
        </p>
      </CardContent>
    </Card>
  );
}
