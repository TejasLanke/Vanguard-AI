import type { ButtonHTMLAttributes } from "react";
import { cn } from "@/lib/utils";
export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> { variant?: "primary" | "secondary" | "ghost"; }
export function Button({ className, variant = "primary", ...props }: ButtonProps) { return <button className={cn("inline-flex min-h-11 items-center justify-center gap-2 rounded-lg px-5 text-sm font-semibold transition hover:opacity-90 focus-visible:outline focus-visible:outline-2 focus-visible:outline-primary", variant === "primary" && "bg-primary text-white", variant === "secondary" && "border border-line bg-surface text-ink", variant === "ghost" && "bg-transparent text-muted hover:bg-primary/10", className)} {...props} />; }
