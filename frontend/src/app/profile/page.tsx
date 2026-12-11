"use client";

import Link from "next/link";
import { useWorkspace } from "@/components/layout/app-shell";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export default function ProfilePage() {
  const { startups, activeEvaluation, displayCurrency } = useWorkspace();

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <div>
        <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
          Founder Workspace Profile
        </h1>
        <p className="mt-1 text-xs text-[#666666]">
          Local evaluation workspace summary and active preferences
        </p>
      </div>

      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <div className="flex items-center justify-between">
            <CardTitle>Workspace Status</CardTitle>
            <Badge variant="positive">Active</Badge>
          </div>
          <CardDescription>
            Evaluations are persisted locally in the VentureBoard backend database
          </CardDescription>
        </CardHeader>
        <CardContent className="pt-4 space-y-3 text-xs">
          <div className="flex items-center justify-between border-b border-[#EDF1F5] pb-2">
            <span className="text-[#666666]">Default Currency / Locale</span>
            <span className="font-semibold text-[#191919]">{displayCurrency} (en-IN)</span>
          </div>
          <div className="flex items-center justify-between border-b border-[#EDF1F5] pb-2">
            <span className="text-[#666666]">Saved Startup Evaluations</span>
            <span className="font-semibold tabular-nums text-[#191919]">{startups.length}</span>
          </div>
          <div className="flex items-center justify-between pb-1">
            <span className="text-[#666666]">Active Startup</span>
            <span className="font-semibold text-[#191919]">
              {activeEvaluation?.startup.startup_name ?? "None selected"}
            </span>
          </div>

          <div className="pt-2 flex gap-2">
            <Link href="/evaluations/new">
              <Button size="sm">New Evaluation</Button>
            </Link>
            <Link href="/settings">
              <Button size="sm" variant="secondary">
                Workspace Settings
              </Button>
            </Link>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
