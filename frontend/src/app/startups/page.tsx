"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { ClipboardEdit, ExternalLink, Plus, Trash2 } from "lucide-react";
import { useWorkspace } from "@/components/layout/app-shell";
import { EmptyStartupState } from "@/components/shared/empty-startup-state";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { formatCurrency } from "@/lib/utils";

export default function StartupsPage() {
  const router = useRouter();
  const {
    startups,
    selectedStartup,
    displayCurrency,
    selectStartup,
    deleteStartupById,
    searchQuery,
  } = useWorkspace();

  if (startups.length === 0) {
    return (
      <div className="space-y-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-[#191919]">My Startups</h1>
          <p className="mt-0.5 text-xs text-[#666666]">
            Your saved startup ideas, adaptive questionnaires, and feasibility assessments
          </p>
        </div>
        <EmptyStartupState />
      </div>
    );
  }

  const q = searchQuery.trim().toLowerCase();
  const filtered = q
    ? startups.filter(
        (s) =>
          s.startup_name.toLowerCase().includes(q) ||
          s.industry.toLowerCase().includes(q) ||
          s.business_model.toLowerCase().includes(q)
      )
    : startups;

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-[#191919]">
            My Startups ({startups.length})
          </h1>
          <p className="mt-0.5 text-xs text-[#666666]">
            Select an active startup workspace, revise questionnaire inputs, or start a new
            evaluation
          </p>
        </div>

        <Link href="/evaluations/new">
          <Button size="sm">
            <Plus className="h-3.5 w-3.5" />
            New Evaluation
          </Button>
        </Link>
      </div>

      <Card>
        <CardHeader className="border-b border-[#EDF1F5] pb-3">
          <CardTitle>Evaluated Startup Portfolio</CardTitle>
          <CardDescription>
            Real persisted evaluations stored in the VentureBoard database
          </CardDescription>
        </CardHeader>
        <CardContent className="px-0 pb-0">
          <Table>
            <TableHeader>
              <TableRow>
                <TableHead className="pl-5">Startup</TableHead>
                <TableHead>Classification</TableHead>
                <TableHead>Market Location</TableHead>
                <TableHead>Feasibility</TableHead>
                <TableHead className="text-right">Annual Revenue</TableHead>
                <TableHead className="text-right">Capital Req.</TableHead>
                <TableHead>Questionnaire</TableHead>
                <TableHead className="pr-5 text-right">Actions</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filtered.map((item) => {
                const isActive = item.id === selectedStartup?.id;
                const score = item.summary.overall_score;
                return (
                  <TableRow key={item.id} className={isActive ? "bg-[#0A66C2]/5" : ""}>
                    <TableCell className="pl-5">
                      <div className="flex items-center gap-1.5 font-semibold text-[#191919]">
                        <span>{item.startup_name}</span>
                        {item.is_demo && <Badge variant="warning">Demo</Badge>}
                        {isActive && <Badge variant="primary">Active</Badge>}
                      </div>
                      <div className="text-[11px] text-[#666666]">{item.industry}</div>
                    </TableCell>
                    <TableCell>
                      <div className="flex items-center gap-1.5">
                        <Badge variant="outline">{item.business_type}</Badge>
                        <span className="text-xs text-[#666666]">{item.business_model}</span>
                      </div>
                    </TableCell>
                    <TableCell className="text-xs text-[#666666]">
                      {item.target_city_market}, {item.state_region}
                    </TableCell>
                    <TableCell>
                      {score !== null ? (
                        <span className="font-semibold tabular-nums text-[#191919]">
                          {score}/100
                        </span>
                      ) : (
                        <Badge variant="outline">Insufficient info</Badge>
                      )}
                    </TableCell>
                    <TableCell className="text-right tabular-nums font-medium">
                      {formatCurrency(item.summary.annual_revenue_inr, true, displayCurrency)}
                    </TableCell>
                    <TableCell className="text-right tabular-nums text-[#666666]">
                      {formatCurrency(item.summary.recommended_capital_inr, true, displayCurrency)}
                    </TableCell>
                    <TableCell className="tabular-nums text-xs">
                      {item.summary.completion_pct}%
                    </TableCell>
                    <TableCell className="pr-5">
                      <div className="flex items-center justify-end gap-1.5">
                        <Button
                          type="button"
                          size="sm"
                          variant={isActive ? "default" : "secondary"}
                          onClick={async () => {
                            await selectStartup(item.id);
                            router.push("/");
                          }}
                        >
                          <ExternalLink className="h-3.5 w-3.5" />
                          Open
                        </Button>
                        <Link href={`/evaluations/${item.id}`}>
                          <Button type="button" size="sm" variant="secondary">
                            <ClipboardEdit className="h-3.5 w-3.5" />
                            Inputs
                          </Button>
                        </Link>
                        <Button
                          type="button"
                          size="icon"
                          variant="ghost"
                          aria-label={`Delete ${item.startup_name}`}
                          onClick={() => void deleteStartupById(item.id)}
                        >
                          <Trash2 className="h-3.5 w-3.5 text-[#C74747]" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                );
              })}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </div>
  );
}
