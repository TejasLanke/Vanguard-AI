import { investigationMessages, investigationMetrics, alertTrend } from "@/data/mockData";
import { ChatBubble } from "@/components/ChatBubble";
import { PromptInput } from "@/components/PromptInput";
import { MetricCard } from "@/components/MetricCard";
import { ChartCard } from "@/components/ChartCard";
import { Card } from "@/components/ui/Card";
import { Sparkles } from "@/components/ui/Icon";
export interface InvestigationWorkspaceProps { }
export function InvestigationWorkspace(_: InvestigationWorkspaceProps) { return <main className="min-w-0 bg-canvas p-5 md:p-8"><Card className="p-6 md:p-8"><div className="mb-8 flex items-center gap-3 border-b border-line pb-6"><Sparkles className="text-primary" size={28} /><h1 className="text-2xl font-semibold md:text-3xl">Vanguard Assistant</h1></div><div className="space-y-7">{investigationMessages.map((message, index) => <ChatBubble key={`${message.role}-${index}`} message={message} />)}</div><div className="mt-8 border-t border-line pt-6"><PromptInput /></div></Card><div className="mt-8 grid grid-cols-2 gap-5 xl:grid-cols-4">{investigationMetrics.map((metric) => <MetricCard key={metric.label} metric={metric} />)}</div><div className="mt-8 grid gap-5 xl:grid-cols-2"><ChartCard title="Alerts over Time" points={alertTrend} /><ChartCard title="Severity Distribution" points={alertTrend} variant="donut" /></div></main>; }
