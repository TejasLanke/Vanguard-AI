"use client";
import { ArrowUp } from "lucide-react";
import { usePrompt } from "@/hooks/usePrompt";
import { Button } from "@/components/ui/Button";
export interface PromptInputProps { placeholder?: string; disabled?: boolean; onSubmit: (message: string) => Promise<void> | void; }
export function PromptInput({ placeholder = "Ask a follow-up or investigate a specific IP...", disabled = false, onSubmit }: PromptInputProps) { const prompt = usePrompt(); return <form className="flex gap-3" onSubmit={async (event) => { event.preventDefault(); if (!prompt.value.trim() || disabled) return; await onSubmit(prompt.value.trim()); prompt.clear(); }}><input value={prompt.value} disabled={disabled} onChange={(event) => prompt.setValue(event.target.value)} placeholder={placeholder} aria-label="Investigation prompt" className="min-h-14 flex-1 border border-line bg-surface px-5 text-base text-ink outline-none placeholder:text-muted focus:border-primary disabled:opacity-60" /><Button type="submit" disabled={disabled} className="min-w-32">Send <ArrowUp size={17} /></Button></form>; }
