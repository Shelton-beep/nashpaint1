import type { FC, ReactNode } from "react";
import Image from "next/image";
import { cn } from "../lib/utils";
import { ProductCard } from "./ProductCard";
import nashLogo from "../assets/icon-02-primary.png";

interface Product {
  id: number;
  name: string;
  description?: string | null;
  line: string;
  type: string;
  finish?: string | null;
  color_hex?: string | null;
  image_url?: string | null;
  price?: number | null;
  purchase_link?: string | null;
}

interface ChatMessageBubbleProps {
  role: "user" | "assistant";
  children: ReactNode;
  images?: string[];
  products?: Product[];
}

// Simple markdown renderer for basic formatting
const renderMarkdown = (text: string): ReactNode => {
  // Split by lines first to handle lists
  const lines = text.split("\n");
  
  if (lines.length > 1) {
    return (
      <div className="space-y-1.5">
        {lines.map((line, lineIdx) => {
          const trimmed = line.trim();
          if (!trimmed) return <br key={lineIdx} />;
          
          // Handle headers (### Header)
          if (trimmed.startsWith("### ")) {
            return (
              <h3 key={lineIdx} className="font-bold text-base mt-3 mb-1 text-neutral-800">
                {renderInlineMarkdown(trimmed.replace(/^###\s+/, ""))}
              </h3>
            );
          }
          if (trimmed.startsWith("## ")) {
            return (
              <h2 key={lineIdx} className="font-bold text-lg mt-3 mb-1 text-neutral-800">
                {renderInlineMarkdown(trimmed.replace(/^##\s+/, ""))}
              </h2>
            );
          }
          if (trimmed.startsWith("# ")) {
            return (
              <h1 key={lineIdx} className="font-bold text-xl mt-3 mb-1 text-neutral-800">
                {renderInlineMarkdown(trimmed.replace(/^#\s+/, ""))}
              </h1>
            );
          }
          
          // Handle bullet lists (- item)
          if (trimmed.startsWith("- ")) {
            return (
              <div key={lineIdx} className="flex gap-2">
                <span className="text-neutral-600">•</span>
                <span>{renderInlineMarkdown(trimmed.replace(/^-\s+/, ""))}</span>
              </div>
            );
          }
          
          // Handle numbered lists (1. item)
          const numberedMatch = trimmed.match(/^(\d+)\.\s(.+)$/);
          if (numberedMatch) {
            return (
              <div key={lineIdx} className="flex gap-2">
                <span className="font-semibold text-neutral-700">{numberedMatch[1]}.</span>
                <span>{renderInlineMarkdown(numberedMatch[2])}</span>
              </div>
            );
          }
          
          // Regular paragraph
          return (
            <div key={lineIdx}>{renderInlineMarkdown(trimmed)}</div>
          );
        })}
      </div>
    );
  }
  
  return renderInlineMarkdown(text);
};

// Render inline markdown (bold, etc.)
const renderInlineMarkdown = (text: string): ReactNode => {
  const parts: ReactNode[] = [];
  let lastIndex = 0;
  let key = 0;
  
  // Handle bold **text**
  const boldRegex = /\*\*(.+?)\*\*/g;
  let match;
  
  while ((match = boldRegex.exec(text)) !== null) {
    // Add text before the match
    if (match.index > lastIndex) {
      parts.push(text.slice(lastIndex, match.index));
    }
    // Add bold text
    parts.push(
      <strong key={key++} className="font-semibold">
        {match[1]}
      </strong>
    );
    lastIndex = match.index + match[0].length;
  }
  
  // Add remaining text
  if (lastIndex < text.length) {
    parts.push(text.slice(lastIndex));
  }
  
  return parts.length > 0 ? <>{parts}</> : <>{text}</>;
};

export const ChatMessageBubble: FC<ChatMessageBubbleProps> = ({ role, children, images, products }) => {
  const isUser = role === "user";
  const content = typeof children === "string" ? renderMarkdown(children) : children;
  
  return (
    <div
      className={cn(
        "flex gap-2 text-sm",
        isUser ? "justify-end" : "justify-start"
      )}
    >
      {!isUser && (
        <div className="mt-1 h-7 w-7 shrink-0 rounded-full bg-np-red flex items-center justify-center overflow-hidden">
          <Image
            src={nashLogo}
            alt="Nash Paints AI"
            width={28}
            height={28}
            className="h-full w-full object-contain"
          />
        </div>
      )}
      <div
        className={cn(
          "max-w-[75%] rounded-2xl px-3 py-2 shadow-sm",
          isUser
            ? "rounded-br-sm bg-np-red text-white"
            : "rounded-bl-sm bg-white text-neutral-900"
        )}
      >
        <div className="space-y-2">
          {content}
          {images && images.length > 0 && (
            <div className="mt-2 space-y-2">
              {images.map((imgUrl, idx) => (
                <img
                  key={idx}
                  src={imgUrl}
                  alt={`Generated image ${idx + 1}`}
                  className="rounded-lg max-w-full h-auto"
                />
              ))}
            </div>
          )}
          {products && products.length > 0 && (
            <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-3">
              {products.map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
            </div>
          )}
        </div>
      </div>
      {isUser && (
        <div className="mt-1 h-7 w-7 shrink-0 rounded-full bg-neutral-700 text-[10px] font-bold uppercase text-white flex items-center justify-center">
          You
        </div>
      )}
    </div>
  );
};


