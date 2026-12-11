"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { ventureApi } from "@/lib/api";
import type { DisplayCurrency } from "@/lib/utils";
import type { EvaluationBundle, StartupListItem } from "@/types/ventureboard";
import { Sidebar } from "./sidebar";
import { Topbar } from "./topbar";

const ACTIVE_ID_STORAGE_KEY = "ventureboard_active_startup_id";

interface WorkspaceContextValue {
  startups: StartupListItem[];
  selectedStartup: StartupListItem | null;
  activeEvaluation: EvaluationBundle | null;
  loading: boolean;
  apiError: string | null;
  searchQuery: string;
  setSearchQuery: (q: string) => void;
  displayCurrency: DisplayCurrency;
  setDisplayCurrency: (curr: DisplayCurrency) => void;
  selectStartup: (startupId: string) => Promise<void>;
  refreshWorkspaces: (preferredId?: string) => Promise<void>;
  setActiveEvaluationDirect: (bundle: EvaluationBundle) => void;
  loadDemoStartup: () => Promise<void>;
  deleteStartupById: (startupId: string) => Promise<void>;
}

const WorkspaceContext = createContext<WorkspaceContextValue | undefined>(undefined);

export function useWorkspace() {
  const ctx = useContext(WorkspaceContext);
  if (!ctx) {
    throw new Error("useWorkspace must be used within AppShell");
  }
  return ctx;
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [startups, setStartups] = useState<StartupListItem[]>([]);
  const [activeEvaluation, setActiveEvaluation] = useState<EvaluationBundle | null>(null);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [apiError, setApiError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [displayCurrency, setDisplayCurrency] = useState<DisplayCurrency>("INR");

  const selectStartup = useCallback(async (startupId: string) => {
    setSelectedId(startupId);
    if (typeof window !== "undefined") {
      window.localStorage.setItem(ACTIVE_ID_STORAGE_KEY, startupId);
    }
    try {
      const bundle = await ventureApi.getEvaluation(startupId);
      setActiveEvaluation(bundle);
      setDisplayCurrency(bundle.display_currency ?? "INR");
      setApiError(null);
    } catch (err) {
      setApiError(err instanceof Error ? err.message : "Failed to load evaluation.");
    }
  }, []);

  const refreshWorkspaces = useCallback(
    async (preferredId?: string) => {
      setLoading(true);
      try {
        const [{ items }, scoringSettings] = await Promise.all([
          ventureApi.listStartups(),
          ventureApi.getScoringSettings().catch(() => null),
        ]);
        setStartups(items);
        if (scoringSettings?.display_currency) {
          setDisplayCurrency(scoringSettings.display_currency);
        }
        setApiError(null);

        if (items.length === 0) {
          setSelectedId(null);
          setActiveEvaluation(null);
          if (typeof window !== "undefined") {
            window.localStorage.removeItem(ACTIVE_ID_STORAGE_KEY);
          }
          return;
        }

        const storedId =
          typeof window !== "undefined"
            ? window.localStorage.getItem(ACTIVE_ID_STORAGE_KEY)
            : null;
        const targetId =
          (preferredId && items.some((x) => x.id === preferredId) ? preferredId : null) ??
          (storedId && items.some((x) => x.id === storedId) ? storedId : null) ??
          items[0].id;

        setSelectedId(targetId);
        if (typeof window !== "undefined") {
          window.localStorage.setItem(ACTIVE_ID_STORAGE_KEY, targetId);
        }
        const bundle = await ventureApi.getEvaluation(targetId);
        setActiveEvaluation(bundle);
      } catch (err) {
        setApiError(
          err instanceof Error
            ? err.message
            : "Could not reach the VentureBoard backend API."
        );
      } finally {
        setLoading(false);
      }
    },
    []
  );

  useEffect(() => {
    let active = true;
    Promise.all([
      ventureApi.listStartups(),
      ventureApi.getScoringSettings().catch(() => null),
    ])
      .then(async ([{ items }, scoringSettings]) => {
        if (!active) return;
        setStartups(items);
        if (scoringSettings?.display_currency) {
          setDisplayCurrency(scoringSettings.display_currency);
        }
        setApiError(null);

        if (items.length === 0) {
          setSelectedId(null);
          setActiveEvaluation(null);
          if (typeof window !== "undefined") {
            window.localStorage.removeItem(ACTIVE_ID_STORAGE_KEY);
          }
          return;
        }

        const storedId =
          typeof window !== "undefined"
            ? window.localStorage.getItem(ACTIVE_ID_STORAGE_KEY)
            : null;
        const targetId =
          (storedId && items.some((x) => x.id === storedId) ? storedId : null) ??
          items[0].id;

        setSelectedId(targetId);
        if (typeof window !== "undefined") {
          window.localStorage.setItem(ACTIVE_ID_STORAGE_KEY, targetId);
        }
        const bundle = await ventureApi.getEvaluation(targetId);
        if (active) setActiveEvaluation(bundle);
      })
      .catch((err) => {
        if (!active) return;
        setApiError(
          err instanceof Error
            ? err.message
            : "Could not reach the VentureBoard backend API."
        );
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const setActiveEvaluationDirect = useCallback((bundle: EvaluationBundle) => {
    setActiveEvaluation(bundle);
    setSelectedId(bundle.startup.id);
    if (typeof window !== "undefined") {
      window.localStorage.setItem(ACTIVE_ID_STORAGE_KEY, bundle.startup.id);
    }
  }, []);

  const loadDemoStartup = useCallback(async () => {
    const bundle = await ventureApi.createIsolatedDemo();
    await refreshWorkspaces(bundle.startup.id);
  }, [refreshWorkspaces]);

  const deleteStartupById = useCallback(
    async (startupId: string) => {
      await ventureApi.deleteStartup(startupId);
      await refreshWorkspaces();
    },
    [refreshWorkspaces]
  );

  const selectedStartup = startups.find((s) => s.id === selectedId) ?? null;
  const missingCount = activeEvaluation?.feasibility.missing_information.length ?? 0;

  return (
    <WorkspaceContext.Provider
      value={{
        startups,
        selectedStartup,
        activeEvaluation,
        loading,
        apiError,
        searchQuery,
        setSearchQuery,
        displayCurrency,
        setDisplayCurrency,
        selectStartup,
        refreshWorkspaces,
        setActiveEvaluationDirect,
        loadDemoStartup,
        deleteStartupById,
      }}
    >
      <div className="min-h-screen bg-[#F3F6F8] text-[#191919]">
        <Sidebar mobileOpen={mobileOpen} onCloseMobile={() => setMobileOpen(false)} />

        <div className="flex min-h-screen flex-col lg:pl-60">
          <Topbar
            startups={startups}
            selectedStartup={selectedStartup}
            onSelectStartup={(id) => void selectStartup(id)}
            searchQuery={searchQuery}
            onSearchChange={setSearchQuery}
            onOpenMobileMenu={() => setMobileOpen(true)}
            displayCurrency={displayCurrency}
            missingCount={missingCount}
          />

          <main className="flex-1 p-4 lg:p-6">
            <div className="mx-auto max-w-[1440px]">{children}</div>
          </main>
        </div>
      </div>
    </WorkspaceContext.Provider>
  );
}
