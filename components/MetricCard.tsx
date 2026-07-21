import { Card } from "@/components/ui/Card";
import type { Metric } from "@/types";
export interface MetricCardProps { metric: Metric; }
export function MetricCard({ metric }: MetricCardProps) { return <Card className="p-6 text-center"><p className="text-xs font-bold uppercase tracking-[0.18em] text-muted">{metric.label}</p><p className={metric.status === "critical" ? "mt-3 text-3xl font-bold text-danger" : metric.status === "neutral" ? "mt-3 font-mono text-xl font-bold text-primary" : "mt-3 text-3xl font-bold text-ink"}>{metric.value}</p></Card>; }
