/**
 * Chat Messages Component - Fixed Auto-Scroll
 */

import { useEffect, useRef } from "react";
import { Message } from "@/types/chat.types";
import { ChatMessage } from "./ChatMessage";
import { TypingIndicator } from "./TypingIndicator";

interface ChatMessagesProps {
  messages: Message[];
  isLoading: boolean;
}

export function ChatMessages({ messages, isLoading }: ChatMessagesProps) {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when messages change or loading state changes
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  if (messages.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full px-6 text-center">
        <h3 className="text-xl font-semibold mb-2 text-gray-800 dark:text-gray-200"></h3>
      </div>
    );
  }

  return (
    <div className="flex flex-col px-6 py-6 space-y-4 overflow-y-scroll">
      {messages.map((message) => (
        <ChatMessage key={message.id} message={message} />
      ))}

      {/* Typing Indicator */}
      {isLoading && (
        <div className="flex items-start gap-3">
          <TypingIndicator />
        </div>
      )}

      {/* Scroll anchor - Always at the bottom */}
      <div ref={messagesEndRef} />
    </div>
  );
}
