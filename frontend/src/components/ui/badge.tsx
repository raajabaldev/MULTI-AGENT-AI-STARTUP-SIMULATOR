import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center gap-1 rounded border px-2 py-0.5 text-[11px] font-medium transition-colors",
  {
    variants: {
      variant: {
        default: "border-[#E2E8F0] bg-[#F3F6F8] text-[#191919]",
        primary: "border-[#0A66C2]/20 bg-[#0A66C2]/8 text-[#0A66C2]",
        positive: "border-[#26865B]/25 bg-[#26865B]/10 text-[#26865B]",
        warning: "border-[#D69E36]/30 bg-[#D69E36]/12 text-[#9A6E1B]",
        negative: "border-[#C74747]/25 bg-[#C74747]/10 text-[#C74747]",
        outline: "border-[#CBD5E1] bg-white text-[#666666]",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLSpanElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return <span className={cn(badgeVariants({ variant }), className)} {...props} />;
}

export { Badge, badgeVariants };
