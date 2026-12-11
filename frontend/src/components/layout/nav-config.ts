import type { LucideIcon } from "lucide-react";
import {
  BarChart3,
  BriefcaseBusiness,
  Calculator,
  FileText,
  Globe2,
  HelpCircle,
  LayoutDashboard,
  MessageSquareText,
  PlusCircle,
  Scale,
  Settings,
  SlidersHorizontal,
  Swords,
  UserCircle,
} from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
  description: string;
}

export const PRIMARY_NAV_ITEMS: NavItem[] = [
  {
    label: "Overview",
    href: "/",
    icon: LayoutDashboard,
    description: "Executive feasibility metrics, financial performance, and intelligence summary.",
  },
  {
    label: "My Startups",
    href: "/startups",
    icon: BriefcaseBusiness,
    description: "Saved startup workspaces, evaluation statuses, and portfolio comparisons.",
  },
  {
    label: "New Evaluation",
    href: "/evaluations/new",
    icon: PlusCircle,
    description: "Submit a new business idea and complete the adaptive questionnaire.",
  },
  {
    label: "Market Intelligence",
    href: "/market-intelligence",
    icon: Globe2,
    description: "TAM/SAM/SOM sizing, industry growth, customer segmentation, and cited sources.",
  },
  {
    label: "Economics",
    href: "/economics",
    icon: Scale,
    description: "Deterministic production, cost curves (FC/VC/AC/MC), elasticity, and equilibrium.",
  },
  {
    label: "Financial Analysis",
    href: "/financial-analysis",
    icon: Calculator,
    description: "NPV, IRR, ROI, break-even, CAC/LTV, burn rate, runway, and cash flow tables.",
  },
  {
    label: "Competitor Analysis",
    href: "/competitor-analysis",
    icon: Swords,
    description: "Competitor benchmarking, pricing positioning, and market share estimates.",
  },
  {
    label: "AI Boardroom",
    href: "/ai-boardroom",
    icon: MessageSquareText,
    description: "Orchestrated 6-agent executive review and Entrepreneur Advisor responsibilities.",
  },
  {
    label: "Scenario Simulator",
    href: "/scenario-simulator",
    icon: SlidersHorizontal,
    description: "Interactive Base, Optimistic, and Pessimistic what-if sensitivity modeling.",
  },
  {
    label: "Reports",
    href: "/reports",
    icon: FileText,
    description: "Explainable feasibility dossiers, assumptions ledger, and downloadable exports.",
  },
];

export const BOTTOM_NAV_ITEMS: NavItem[] = [
  {
    label: "Settings",
    href: "/settings",
    icon: Settings,
    description: "Scoring weights, currency preferences, and workspace configuration.",
  },
  {
    label: "Help and Support",
    href: "/support",
    icon: HelpCircle,
    description: "Methodology documentation, formula glossary, and academic reference guide.",
  },
  {
    label: "User Profile",
    href: "/profile",
    icon: UserCircle,
    description: "Account details, founder readiness profile, and session preferences.",
  },
];

export { BarChart3 };
