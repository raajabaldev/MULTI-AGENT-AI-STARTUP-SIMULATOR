"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Bell,
  Building2,
  ChevronDown,
  Menu,
  Plus,
  Search,
  Settings,
  User,
} from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import type { StartupListItem } from "@/types/ventureboard";
import type { DisplayCurrency } from "@/lib/utils";

interface TopbarProps {
  startups: StartupListItem[];
  selectedStartup: StartupListItem | null;
  onSelectStartup: (startupId: string) => void;
  searchQuery: string;
  onSearchChange: (value: string) => void;
  onOpenMobileMenu: () => void;
  displayCurrency: DisplayCurrency;
  missingCount: number;
}

export function Topbar({
  startups,
  selectedStartup,
  onSelectStartup,
  searchQuery,
  onSearchChange,
  onOpenMobileMenu,
  displayCurrency,
  missingCount,
}: TopbarProps) {
  const [workspaceOpen, setWorkspaceOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);

  const closeAllMenus = () => {
    setWorkspaceOpen(false);
    setNotificationsOpen(false);
    setAccountOpen(false);
  };

  return (
    <header className="sticky top-0 z-20 flex h-14 items-center justify-between border-b border-[#E2E8F0] bg-white px-4 lg:px-6">
      {/* Left: Mobile trigger + Search */}
      <div className="flex flex-1 items-center gap-3">
        <button
          type="button"
          onClick={onOpenMobileMenu}
          aria-label="Open navigation menu"
          className="inline-flex h-8 w-8 items-center justify-center rounded-md border border-[#E2E8F0] text-[#191919] hover:bg-[#F3F6F8] lg:hidden"
        >
          <Menu className="h-4 w-4" />
        </button>

        <div className="relative w-full max-w-md">
          <Search className="pointer-events-none absolute top-1/2 left-2.5 h-3.5 w-3.5 -translate-y-1/2 text-[#8C95A3]" />
          <Input
            type="search"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Filter startups, metrics, or assumptions..."
            aria-label="Global workspace search"
            className="pl-8 bg-[#F8FAFC] border-[#E2E8F0] focus-visible:bg-white"
          />
        </div>
      </div>

      {/* Right: Currency badge, Workspace switcher, Notifications, Account */}
      <div className="flex items-center gap-2 sm:gap-3">
        <Badge variant="outline" className="hidden md:inline-flex">
          {displayCurrency === "INR" ? "₹ INR (en-IN)" : "$ USD"}
        </Badge>

        {/* Active Startup Switcher */}
        <div className="relative">
          <button
            type="button"
            onClick={() => {
              const next = !workspaceOpen;
              closeAllMenus();
              setWorkspaceOpen(next);
            }}
            className="flex items-center gap-2 rounded-md border border-[#E2E8F0] bg-[#F8FAFC] px-2.5 py-1.5 text-left text-xs transition-colors hover:bg-[#F3F6F8]"
          >
            <Building2 className="h-3.5 w-3.5 text-[#0A66C2]" />
            {selectedStartup ? (
              <div className="hidden sm:flex items-center gap-1.5 font-semibold text-[#191919]">
                <span className="max-w-[150px] truncate">{selectedStartup.startup_name}</span>
                <span className="rounded bg-[#E8EEF4] px-1.5 py-0.5 text-[10px] font-medium text-[#172B4D]">
                  {selectedStartup.business_model}
                </span>
                {selectedStartup.is_demo && <Badge variant="warning">Demo</Badge>}
              </div>
            ) : (
              <span className="hidden sm:inline font-medium text-[#666666]">
                No Active Startup
              </span>
            )}
            <span className="font-semibold text-[#191919] sm:hidden">
              {selectedStartup ? selectedStartup.startup_name.split(" ")[0] : "Startups"}
            </span>
            <ChevronDown className="h-3.5 w-3.5 text-[#666666]" />
          </button>

          {workspaceOpen && (
            <div className="absolute right-0 mt-1.5 w-80 rounded-lg border border-[#E2E8F0] bg-white p-1.5 shadow-lg">
              <div className="flex items-center justify-between px-2.5 py-1.5">
                <span className="text-[11px] font-semibold tracking-wider text-[#666666] uppercase">
                  Startup Workspaces ({startups.length})
                </span>
              </div>
              <div className="my-1 border-t border-[#EDF1F5]" />
              {startups.length === 0 ? (
                <div className="px-2.5 py-3 text-xs text-[#666666]">
                  No startup evaluations saved yet.
                </div>
              ) : (
                <div className="max-h-64 overflow-y-auto space-y-0.5">
                  {startups.map((item) => {
                    const active = item.id === selectedStartup?.id;
                    return (
                      <button
                        key={item.id}
                        type="button"
                        onClick={() => {
                          onSelectStartup(item.id);
                          setWorkspaceOpen(false);
                        }}
                        className={`flex w-full items-center justify-between gap-2 rounded-md px-2.5 py-2 text-left text-xs transition-colors ${
                          active
                            ? "bg-[#0A66C2]/8 text-[#0A66C2]"
                            : "hover:bg-[#F3F6F8] text-[#191919]"
                        }`}
                      >
                        <div className="min-w-0">
                          <div className="flex items-center gap-1.5 font-semibold">
                            <span className="truncate">{item.startup_name}</span>
                            {item.is_demo && <Badge variant="warning">Demo</Badge>}
                          </div>
                          <div className="truncate text-[11px] text-[#666666]">
                            {item.business_type} · {item.business_model} · {item.target_city_market}
                          </div>
                        </div>
                        <span className="shrink-0 tabular-nums text-[11px] font-semibold text-[#172B4D]">
                          {item.summary.overall_score !== null
                            ? `${item.summary.overall_score}/100`
                            : "Pending"}
                        </span>
                      </button>
                    );
                  })}
                </div>
              )}
              <div className="mt-1 border-t border-[#EDF1F5] pt-1">
                <Link
                  href="/evaluations/new"
                  onClick={() => setWorkspaceOpen(false)}
                  className="flex items-center gap-1.5 rounded-md px-2.5 py-1.5 text-xs font-medium text-[#0A66C2] hover:bg-[#F3F6F8]"
                >
                  <Plus className="h-3.5 w-3.5" />
                  New Startup Evaluation
                </Link>
              </div>
            </div>
          )}
        </div>

        {/* Notifications */}
        <div className="relative">
          <Button
            type="button"
            variant="secondary"
            size="icon"
            aria-label="Notifications"
            onClick={() => {
              const next = !notificationsOpen;
              closeAllMenus();
              setNotificationsOpen(next);
            }}
            className="relative"
          >
            <Bell className="h-4 w-4 text-[#666666]" />
            {missingCount > 0 && (
              <span className="absolute top-1.5 right-1.5 h-1.5 w-1.5 rounded-full bg-[#D69E36]" />
            )}
          </Button>

          {notificationsOpen && (
            <div className="absolute right-0 mt-1.5 w-80 rounded-lg border border-[#E2E8F0] bg-white p-3 shadow-lg">
              <div className="flex items-center justify-between border-b border-[#EDF1F5] pb-2">
                <span className="text-xs font-semibold text-[#191919]">Evaluation Alerts</span>
                <Badge variant={missingCount > 0 ? "warning" : "positive"}>
                  {missingCount > 0 ? `${missingCount} Missing` : "Complete"}
                </Badge>
              </div>
              <div className="mt-2 space-y-2 text-xs">
                {!selectedStartup ? (
                  <div className="rounded-md bg-[#F8FAFC] p-2 text-[#666666]">
                    Submit a startup idea in New Evaluation to begin tracking missing variables and
                    feasibility warnings.
                  </div>
                ) : missingCount > 0 ? (
                  <div className="rounded-md bg-[#FFFBEB] p-2 text-[#7C5811]">
                    {missingCount} required or unknown variable(s) affect calculations for{" "}
                    <strong>{selectedStartup.startup_name}</strong>.{" "}
                    <Link
                      href={`/evaluations/${selectedStartup.id}`}
                      onClick={() => setNotificationsOpen(false)}
                      className="font-semibold text-[#0A66C2] underline"
                    >
                      Complete questionnaire
                    </Link>
                  </div>
                ) : (
                  <div className="rounded-md bg-[#F8FAFC] p-2 text-[#26865B]">
                    All core financial &amp; economic inputs are populated for{" "}
                    <strong>{selectedStartup.startup_name}</strong>.
                  </div>
                )}
              </div>
            </div>
          )}
        </div>

        {/* Account Menu */}
        <div className="relative">
          <button
            type="button"
            onClick={() => {
              const next = !accountOpen;
              closeAllMenus();
              setAccountOpen(next);
            }}
            className="flex items-center gap-2 rounded-md border border-[#E2E8F0] bg-white py-1 pr-2.5 pl-1.5 text-xs hover:bg-[#F3F6F8]"
          >
            <div className="flex h-6 w-6 items-center justify-center rounded-full bg-[#172B4D] text-[11px] font-semibold text-white">
              VB
            </div>
            <div className="hidden text-left md:block">
              <div className="font-semibold leading-none text-[#191919]">Founder Workspace</div>
              <div className="mt-0.5 text-[10px] leading-none text-[#666666]">
                {startups.length} {startups.length === 1 ? "Evaluation" : "Evaluations"}
              </div>
            </div>
            <ChevronDown className="h-3.5 w-3.5 text-[#666666]" />
          </button>

          {accountOpen && (
            <div className="absolute right-0 mt-1.5 w-48 rounded-lg border border-[#E2E8F0] bg-white p-1.5 shadow-lg">
              <Link
                href="/profile"
                onClick={() => setAccountOpen(false)}
                className="flex items-center gap-2 rounded-md px-2.5 py-1.5 text-xs text-[#191919] hover:bg-[#F3F6F8]"
              >
                <User className="h-3.5 w-3.5 text-[#666666]" />
                User Profile
              </Link>
              <Link
                href="/settings"
                onClick={() => setAccountOpen(false)}
                className="flex items-center gap-2 rounded-md px-2.5 py-1.5 text-xs text-[#191919] hover:bg-[#F3F6F8]"
              >
                <Settings className="h-3.5 w-3.5 text-[#666666]" />
                Settings
              </Link>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
