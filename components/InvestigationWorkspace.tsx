"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { createReport, sendChat } from "@/lib/api";
import type { ChatResponse, InvestigationMessage } from "@/types";
import { ContextPanel } from "@/components/ContextPanel";
import { ChatBubble } from "@/components/ChatBubble";
import { PromptInput } from "@/components/PromptInput";
import { Card } from "@/components/ui/Card";
import { Sparkles } from "@/components/ui/Icon";
import { Button } from "@/components/ui/Button";

export interface InvestigationWorkspaceProps { }

export function InvestigationWorkspace(_: InvestigationWorkspaceProps) {
  const router = useRouter();
  const [messages, setMessages] = useState<InvestigationMessage[]>([]);
  const [conversationId, setConversationId] = useState<string>();
  const [lastResponse, setLastResponse] = useState<ChatResponse>();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string>();

  async function investigate(message: string) {
    setError(undefined);
    setIsLoading(true);
    setMessages((current) => [...current, { role: "user", text: message }]);
    try {
      const response = await sendChat(message, conversationId);
      setConversationId(response.conversation_id);
      setLastResponse(response);
      setMessages((current) => [...current, { role: "assistant", text: response.summary, chips: response.key_findings }]);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "The investigation could not be completed.");
    } finally {
      setIsLoading(false);
    }
  }

  async function generateReport() { if (!conversationId) return; try { const report = await createReport(conversationId); router.push(`/reports/${report.report_id}`); } catch (requestError) { setError(requestError instanceof Error ? requestError.message : "The report could not be generated."); } }
  return <div className="grid min-w-0 xl:grid-cols-[minmax(0,1fr)_360px]"><main className="min-w-0 bg-canvas p-5 md:p-8"><Card className="p-6 md:p-8"><div className="mb-8 flex items-center justify-between gap-3 border-b border-line pb-6"><div className="flex items-center gap-3"><Sparkles className="text-primary" size={28} /><h1 className="text-2xl font-semibold md:text-3xl">Vanguard Assistant</h1></div>{conversationId && <Button variant="secondary" onClick={generateReport}>Generate Report</Button>}</div>{messages.length === 0 ? <div className="flex min-h-72 flex-col items-center justify-center text-center"><p className="text-xl font-semibold">Start an investigation</p><p className="mt-2 max-w-lg text-muted">Ask a question about your connected SIEM. The assistant will use verified schema and query tools before answering.</p></div> : <div className="space-y-7">{messages.map((message, index) => <ChatBubble key={`${message.role}-${index}`} message={message} />)}</div>}<div className="mt-8 border-t border-line pt-6"><PromptInput disabled={isLoading} onSubmit={investigate} /></div>{isLoading && <p className="mt-3 text-sm text-muted" role="status">Investigating through backend tools…</p>}{error && <p className="mt-3 rounded-lg bg-red-100 px-4 py-3 text-sm text-danger" role="alert">{error}</p>}</Card></main><ContextPanel response={lastResponse} /></div>;
}
