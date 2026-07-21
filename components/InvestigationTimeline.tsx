import type { TimelineEvent } from "@/types";
import { Card } from "@/components/ui/Card";

export function InvestigationTimeline({ events }: { events: TimelineEvent[] }) { return <Card className="p-6"><h2 className="text-xl font-semibold">Investigation Timeline</h2><div className="mt-6 space-y-5">{events.map((event) => <div key={event.id} className="flex gap-4"><div className="mt-1 h-3 w-3 shrink-0 rounded-full bg-primary" /><div><p className="font-semibold">{event.label}</p><p className="text-xs text-muted">{new Date(event.timestamp).toLocaleString()}</p><p className="mt-1 text-sm leading-6 text-muted">{event.detail}</p></div></div>)}</div></Card>; }
