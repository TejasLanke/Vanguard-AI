"use client";

import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowDown, FileText } from "lucide-react";
import { createReport, getSession, sendChat } from "@/lib/api";
import type { InvestigationMessage } from "@/types";
import { ChatBubble } from "@/components/ChatBubble";
import { PromptInput } from "@/components/PromptInput";
import { Sparkles } from "@/components/ui/Icon";
import { Button } from "@/components/ui/Button";
import { SiemStatusCard } from "@/components/SiemStatusCard";

export interface InvestigationWorkspaceProps {
  sessionId?: string;
  onSessionChange?: (sessionId: string) => void;
}

export function InvestigationWorkspace({ sessionId, onSessionChange }: InvestigationWorkspaceProps) {
  const router = useRouter();
  const scrollAreaRef = useRef<HTMLDivElement>(null);
  const [messages, setMessages] = useState<InvestigationMessage[]>([]);
  const [conversationId, setConversationId] = useState<string>(sessionId ?? "");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string>();
  const [showJumpToLatest, setShowJumpToLatest] = useState(false);

  const scrollToLatest = (behavior: ScrollBehavior = "smooth") => {
    scrollAreaRef.current?.scrollTo({ top: scrollAreaRef.current.scrollHeight, behavior });
  };

  useEffect(() => {
    setConversationId(sessionId ?? "");
    setError(undefined);
    if (!sessionId) {
      setMessages([]);
      return;
    }
    void getSession(sessionId)
      .then((session) => {
        setMessages(session.messages.map((message) => ({ role: message.role, text: message.content })));
        requestAnimationFrame(() => scrollToLatest("auto"));
      })
      .catch((requestError: unknown) => {
        setMessages([]);
        setError(requestError instanceof Error ? requestError.message : "The saved investigation could not be loaded.");
      });
  }, [sessionId]);

  useEffect(() => {
    if (messages.length || isLoading) requestAnimationFrame(() => scrollToLatest());
  }, [messages, isLoading]);

  function handleScroll() {
    const element = scrollAreaRef.current;
    if (!element) return;
    setShowJumpToLatest(element.scrollHeight - element.scrollTop - element.clientHeight > 120);
  }

  async function investigate(message: string) {
    setError(undefined);
    setIsLoading(true);
    setMessages((current) => [...current, { role: "user", text: message }]);
    try {
      const response = await sendChat(message, conversationId);
      setConversationId(response.conversation_id);
      onSessionChange?.(response.conversation_id);
      setMessages((current) => [
        ...current,
        { role: "assistant", text: response.summary, chips: response.key_findings, charts: response.charts },
      ]);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "The investigation could not be completed.");
    } finally {
      setIsLoading(false);
    }
  }

  async function generateReport() {
    if (!conversationId) return;
    try {
      const report = await createReport(conversationId);
      router.push(`/reports?report=${report.report_id}`);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "The report could not be generated.");
    }
  }

  return (
    <main className="h-screen min-w-0 bg-canvas p-3 md:p-5">
      <section className="relative flex h-full min-h-0 flex-col overflow-hidden rounded-card border border-line bg-surface shadow-card animate-fade-up">
        <div className="flex shrink-0 items-center justify-between gap-3 border-b border-line px-5 py-4 md:px-7">
          <div className="flex items-center gap-3"><Sparkles className="text-primary" size={24} /><div><h1 className="text-lg font-semibold md:text-xl">Vanguard Assistant</h1><p className="text-xs text-muted">Conversation-led SIEM investigation</p></div></div>
          <SiemStatusCard />
        </div>

        <div ref={scrollAreaRef} onScroll={handleScroll} className="min-h-0 flex-1 overflow-y-auto scroll-smooth">
          {messages.length === 0 ? (
            <div className="flex min-h-full flex-col items-center justify-center px-6 text-center"><Sparkles className="mb-4 text-primary" size={34} /><p className="text-xl font-semibold">Start an investigation</p><p className="mt-2 max-w-lg text-sm leading-6 text-muted md:text-base">Ask about your connected SIEM. Vanguard verifies schema and queries through its backend tools before answering.</p></div>
          ) : (
            <div className="mx-auto max-w-[1440px] space-y-6 px-6 py-5 md:px-10"><div className="flex justify-start"><Button variant="secondary" className="min-h-10 px-3" onClick={generateReport} disabled={!conversationId} aria-label="Generate report" title="Generate report"><FileText size={18} /><span className="hidden sm:inline">Generate report</span></Button></div>{messages.map((message, index) => <ChatBubble key={`${message.role}-${index}`} message={message} />)}{isLoading && <p className="text-sm text-muted" role="status">Investigating through backend tools…</p>}{error && <p className="rounded-lg bg-red-100 px-4 py-3 text-sm text-danger" role="alert">{error}</p>}</div>
          )}
        </div>

        {showJumpToLatest && <button type="button" onClick={() => scrollToLatest()} aria-label="Jump to latest message" className="absolute bottom-28 left-1/2 z-10 flex h-10 w-10 -translate-x-1/2 items-center justify-center rounded-full border border-line bg-surface text-ink shadow-card transition hover:bg-primary hover:text-white"><ArrowDown size={19} /></button>}
        <div className="shrink-0 border-t border-line bg-surface px-4 py-4 md:px-6"><div className="mx-auto max-w-[1440px]"><PromptInput disabled={isLoading} onSubmit={investigate} />{!messages.length && error && <p className="mt-3 rounded-lg bg-red-100 px-4 py-3 text-sm text-danger" role="alert">{error}</p>}</div></div>
      </section>
    </main>
  );
}
