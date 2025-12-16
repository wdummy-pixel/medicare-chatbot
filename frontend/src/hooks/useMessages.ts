/**
 * useMessages Hook - Dynamic Welcome Message
 */
import { useState, useEffect } from 'react';
import { Message } from '@/types/chat.types';
import { v4 as uuidv4 } from 'uuid';

// ✅ Accept welcomeMessage as parameter
const getInitialMessage = (welcomeMessage?: string): Message => ({
  id: uuidv4(),
  text: welcomeMessage || "👋 Hi, I'm your Medicare Assist. How can I help you today?",
  sender: 'bot',
  timestamp: new Date(),
  kind: 'text',
});

export function useMessages(welcomeMessage?: string) {
  const [messages, setMessages] = useState<Message[]>([getInitialMessage(welcomeMessage)]);

  // ✅ Update welcome message when config changes
  useEffect(() => {
    if (messages.length === 1 && messages[0].sender === 'bot' && welcomeMessage) {
      setMessages([getInitialMessage(welcomeMessage)]);
    }
  }, [welcomeMessage]);

  // Listen for clear messages event
  useEffect(() => {
    const handleClearMessages = () => {
      setMessages([getInitialMessage(welcomeMessage)]);
    };

    window.addEventListener('clearChatMessages', handleClearMessages);
    return () => window.removeEventListener('clearChatMessages', handleClearMessages);
  }, [welcomeMessage]);

  const addUserMessage = (text: string, file?: File) => {
    const message: Message = {
      id: uuidv4(),
      text,
      sender: 'user',
      timestamp: new Date(),
      kind: 'text',
      file,
    };
    setMessages((prev) => [...prev, message]);
  };

  const addBotMessage = (text: string, kind: Message['kind'] = 'text', data?: any) => {
    const message: Message = {
      id: uuidv4(),
      text,
      sender: 'bot',
      timestamp: new Date(),
      kind,
      data,
    };
    setMessages((prev) => [...prev, message]);
  };

  const clearMessages = () => {
    setMessages([getInitialMessage(welcomeMessage)]);
  };

  return {
    messages,
    addUserMessage,
    addBotMessage,
    clearMessages,
  };
}
