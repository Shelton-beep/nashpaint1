"use client";

import { useState, useRef } from "react";
import { ChatMessageBubble } from "../../components/ChatMessageBubble";
import { sendChatMessage, type ChatHistoryMessage } from "../../lib/api";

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

interface ChatMessage {
  id: number;
  role: "user" | "assistant";
  content: string;
  images?: string[];
  products?: Product[];
}

export default function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: 1,
      role: "assistant",
      content:
        "Hi, I’m the Nash Paints AI Consultant. Tell me what you’re painting – wall, roof, floor, steel, vehicle or timber – and I’ll recommend a full paint system.",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const handleSend = async () => {
    if (!input.trim()) return;
    const userMessage: ChatMessage = {
      id: Date.now(),
      role: "user",
      content: input.trim(),
    };
    setMessages((prev) => [...prev, userMessage]);
    const userInput = input.trim();
    setInput("");
    setLoading(true);

    try {
      // Build conversation history (exclude the initial greeting and current user message)
      // Clean content to remove internal markers like [PRODUCTS:...] and [IMAGE:...]
      // Include image URLs in history for context
      const history: ChatHistoryMessage[] = messages
        .filter((m) => m.id !== 1) // Exclude initial greeting
        .map((m) => {
          let cleanContent = m.content;
          // Remove [PRODUCTS:...] markers
          cleanContent = cleanContent
            .replace(/\[PRODUCTS:[^\]]*\]/g, "")
            .trim();
          // Remove [IMAGE:...] markers
          cleanContent = cleanContent.replace(/\[IMAGE:[^\]]*\]/g, "").trim();
          return {
            role: m.role,
            content: cleanContent,
            images: m.images, // Include images in history for context
          };
        });

      const res = await sendChatMessage(userInput, history);
      let content = typeof res === "string" ? res : String(res);
      const images: string[] = [];
      let products: Product[] | undefined = undefined;

      // Extract image URLs from response (format: [IMAGE:{"image_url":"..."}])
      const imageMatch = content.match(/\[IMAGE:({[^}]+})\]/);
      if (imageMatch) {
        try {
          const imageData = JSON.parse(imageMatch[1]);
          if (imageData.image_url) {
            images.push(imageData.image_url);
            // Remove the image marker from content
            content = content.replace(/\[IMAGE:\{[^}]+\}\]/, "").trim();
          }
        } catch (e) {
          console.error("Failed to parse image data:", e);
        }
      }

      // Extract products from response (format: [PRODUCTS:{"products":[...]}])
      // Find [PRODUCTS: marker and extract JSON by counting brackets
      const productsStartIdx = content.indexOf("[PRODUCTS:");
      if (productsStartIdx !== -1) {
        const jsonStartIdx = productsStartIdx + 9; // After "[PRODUCTS:"

        // Find the opening { of the JSON object
        let jsonObjStart = -1;
        for (let i = jsonStartIdx; i < content.length; i++) {
          if (content[i] === "{") {
            jsonObjStart = i;
            break;
          }
        }

        if (jsonObjStart !== -1) {
          // Count brackets to find the matching }
          let bracketCount = 1;
          let jsonObjEnd = -1;
          for (let i = jsonObjStart + 1; i < content.length; i++) {
            if (content[i] === "{") bracketCount++;
            else if (content[i] === "}") {
              bracketCount--;
              if (bracketCount === 0) {
                jsonObjEnd = i + 1;
                break;
              }
            }
          }

          if (jsonObjEnd > jsonObjStart) {
            // Find the closing ] bracket
            const closingBracketIdx = content.indexOf("]", jsonObjEnd);

            if (closingBracketIdx !== -1) {
              try {
                // Extract and parse JSON
                const jsonStr = content.substring(jsonObjStart, jsonObjEnd);
                const productsData = JSON.parse(jsonStr);

                if (
                  productsData.products &&
                  Array.isArray(productsData.products)
                ) {
                  products = productsData.products;
                }

                // Remove the entire [PRODUCTS:...] marker
                content =
                  content.substring(0, productsStartIdx) +
                  content.substring(closingBracketIdx + 1);
                content = content.trim();
              } catch (e) {
                console.error("Failed to parse products JSON:", e);
                // Still remove the marker even if parsing fails
                content =
                  content.substring(0, productsStartIdx) +
                  content.substring(closingBracketIdx + 1);
                content = content.trim();
              }
            }
          }
        }
      }

      // Fallback: remove any remaining PRODUCTS markers (handles edge cases)
      content = content.replace(/\[PRODUCTS:[^\]]*\]/g, "").trim();

      // Remove any JSON-like objects that might have been output by the LLM
      // Filter out JSON objects like {"action": "...", "prompt": "..."}
      content = content.replace(
        /\{[^{}]*"action"[^{}]*"generate_image"[^{}]*\}/g,
        ""
      );
      content = content.replace(/\{[^{}]*"prompt"[^{}]*\}/g, "");

      // Clean up any extra whitespace
      content = content.trim();

      const assistantMessage: ChatMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content,
        images: images.length > 0 ? images : undefined,
        products: products,
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err: any) {
      const assistantMessage: ChatMessage = {
        id: Date.now() + 1,
        role: "assistant",
        content:
          "I couldn't reach the Nash Paints brain right now. Please confirm the backend is running on port 8000.",
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="mx-auto flex h-[calc(100vh-4rem)] max-w-4xl flex-col px-4 py-4">
      <div className="np-panel flex h-full flex-col overflow-hidden">
        <div className="flex shrink-0 items-center justify-between gap-3 border-b border-white/10 px-4 py-3">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.24em] text-np-red">
              Chat
            </p>
            <p className="text-sm text-neutral-200">
              Chat with the Nash Paints AI Consultant.
            </p>
          </div>
        </div>
        <div className="flex flex-1 flex-col gap-3 overflow-hidden px-4 py-4">
          <div className="flex-1 space-y-3 overflow-y-auto rounded-xl bg-black/40 p-3">
            {messages.map((m) => (
              <ChatMessageBubble
                key={m.id}
                role={m.role}
                images={m.images}
                products={m.products}
              >
                {m.content}
              </ChatMessageBubble>
            ))}
            {loading && (
              <p className="text-xs text-neutral-400">Consultant is typing…</p>
            )}
          </div>
          <div className="shrink-0 rounded-xl bg-black/40 p-3">
            <div className="flex gap-2">
              <div className="relative flex-1">
                <input
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && handleSend()}
                  placeholder="Ask about colours, finishes, primers or coverage…"
                  className="w-full rounded-full border border-neutral-600 bg-black/40 pl-10 pr-3 py-2 text-sm text-white placeholder:text-neutral-500 focus:border-np-red focus:outline-none"
                />
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="absolute left-2 top-1/2 -translate-y-1/2 text-neutral-400 hover:text-np-red transition-colors"
                  title="Attach photo"
                >
                  <svg
                    xmlns="http://www.w3.org/2000/svg"
                    fill="none"
                    viewBox="0 0 24 24"
                    strokeWidth={2}
                    stroke="currentColor"
                    className="h-5 w-5"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      d="M12 4.5v15m7.5-7.5h-15"
                    />
                  </svg>
                </button>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/*"
                  className="hidden"
                  onChange={(e) => {
                    const file = e.target.files?.[0];
                    if (file) {
                      // Handle file upload - for now just show that file was selected
                      // You can add upload logic here later
                      console.log("File selected:", file.name);
                    }
                  }}
                />
              </div>
              <button
                type="button"
                onClick={handleSend}
                disabled={loading}
                className="np-button-primary text-xs"
              >
                Send
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
