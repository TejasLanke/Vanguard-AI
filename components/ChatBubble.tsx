import { BrainCircuit } from "@/components/ui/Icon";
import { ChatChart } from "@/components/ChatChart";
import { MarkdownMessage } from "@/components/MarkdownMessage";
import type { InvestigationMessage } from "@/types";

export interface ChatBubbleProps { message: InvestigationMessage; }

export function ChatBubble({ message }: ChatBubbleProps) {
  return <div className={`${message.role === "user" ? "flex justify-end" : "flex gap-4"} animate-fade-up`}>{message.role === "assistant" && <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-violet-500 text-white"><BrainCircuit size={19} /></div>}<div className={message.role === "user" ? "max-w-[84%] rounded-2xl rounded-br-sm bg-primary px-5 py-3 text-base leading-7 text-white" : "max-w-[95%] rounded-2xl border border-line bg-primary/5 px-5 py-4 text-base leading-7 text-ink"}>{message.role === "assistant" ? <MarkdownMessage content={message.text} /> : <p className="whitespace-pre-wrap">{message.text}</p>}{message.charts?.map((chart) => <ChatChart key={chart.chart_id} chart={chart} />)}{message.chips && <div className="mt-5 flex flex-wrap gap-2">{message.chips.map((chip) => <span key={chip} className="rounded-lg border border-line bg-primary/10 px-3 py-1 text-sm font-semibold text-muted">{chip}</span>)}</div>}</div></div>;
}
