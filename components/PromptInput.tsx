"use client";
import { ArrowUp } from "lucide-react";
import { usePrompt } from "@/hooks/usePrompt";
import { Button } from "@/components/ui/Button";
export interface PromptInputProps { placeholder?: string; }
export function PromptInput({ placeholder = "Ask a follow-up or investigate a specific IP..." }: PromptInputProps) { const prompt = usePrompt(); return <form className="flex gap-3" onSubmit={(event) => { event.preventDefault(); prompt.submit(); }}><input value={prompt.value} onChange={(event) => prompt.setValue(event.target.value)} placeholder={placeholder} aria-label="Investigation prompt" className="min-h-14 flex-1 border border-line bg-surface px-5 text-base text-ink outline-none placeholder:text-muted focus:border-primary" /><Button type="submit" className="min-w-32">Send <ArrowUp size={17} /></Button></form>; }
