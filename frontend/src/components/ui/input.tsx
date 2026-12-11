import * as React from "react";
import { cn } from "@/lib/utils";

const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, type, ...props }, ref) => {
    return (
      <input
        type={type}
        className={cn(
          "flex h-8 w-full rounded-md border border-[#E2E8F0] bg-white px-3 py-1.5 text-xs text-[#191919] placeholder:text-[#8C95A3] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0A66C2]/30 focus-visible:border-[#0A66C2] disabled:cursor-not-allowed disabled:opacity-50",
          className
        )}
        ref={ref}
        {...props}
      />
    );
  }
);
Input.displayName = "Input";

export { Input };
