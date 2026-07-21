import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export interface MarkdownMessageProps {
  content: string;
}

export function MarkdownMessage({ content }: MarkdownMessageProps) {
  const normalizedContent = content.replace(
    /```([a-zA-Z0-9_-]+)?\s*([\s\S]*?)```/g,
    (_match, language: string | undefined, code: string) => `\n\n\`\`\`${language ?? ""}\n${code.trim()}\n\`\`\`\n\n`,
  );

  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        p: ({ children }) => <p className="mb-4 last:mb-0">{children}</p>,
        h1: ({ children }) => <h1 className="mb-3 text-xl font-bold">{children}</h1>,
        h2: ({ children }) => <h2 className="mb-3 text-lg font-bold">{children}</h2>,
        h3: ({ children }) => <h3 className="mb-2 font-bold">{children}</h3>,
        ul: ({ children }) => <ul className="mb-4 list-disc space-y-1 pl-6 last:mb-0">{children}</ul>,
        ol: ({ children }) => <ol className="mb-4 list-decimal space-y-1 pl-6 last:mb-0">{children}</ol>,
        blockquote: ({ children }) => <blockquote className="mb-4 border-l-2 border-primary pl-4 text-muted">{children}</blockquote>,
        code: ({ className, children }) => {
          const isBlock = Boolean(className?.includes("language-"));
          return isBlock ? (
            <code className="block overflow-x-auto rounded-lg bg-ink px-4 py-3 font-mono text-sm leading-6 text-surface">{children}</code>
          ) : (
            <code className="rounded bg-primary/10 px-1.5 py-0.5 font-mono text-[0.9em] text-primary">{children}</code>
          );
        },
        pre: ({ children }) => <pre className="mb-4 overflow-hidden rounded-lg last:mb-0">{children}</pre>,
        a: ({ href, children }) => <a href={href} target="_blank" rel="noreferrer" className="text-primary underline underline-offset-2">{children}</a>,
      }}
    >
      {normalizedContent}
    </ReactMarkdown>
  );
}
