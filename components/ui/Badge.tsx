import type { HTMLAttributes } from "react";
import { cn } from "@/lib/utils";
export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> { tone?: "primary" | "danger" | "success" | "neutral"; }
export function Badge({ className, tone = "neutral", ...props }: BadgeProps) { return <span className={cn("inline-flex rounded-md px-2.5 py-1 text-xs font-semibold", tone === "primary" && "bg-primary/10 text-primary", tone === "danger" && "bg-red-100 text-danger", tone === "success" && "bg-emerald-100 text-success", tone === "neutral" && "bg-slate-100 text-muted", className)} {...props} />; }
