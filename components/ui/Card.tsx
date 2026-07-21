import type { HTMLAttributes } from "react";
import { cn } from "@/lib/utils";
export interface CardProps extends HTMLAttributes<HTMLDivElement> { }
export function Card({ className, ...props }: CardProps) { return <section className={cn("rounded-card border border-line bg-surface shadow-card transition duration-200 hover:shadow-lg", className)} {...props} />; }
