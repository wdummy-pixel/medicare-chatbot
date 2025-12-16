/**
 * Chat Types
 */

export interface ChatRequest {
  text: string;
  sessionId: string;
  hospitalUserId: number;
  file?: File;
  forceNewConversation?: boolean; 
}

export interface ChatResponse {
  message: any;
  sessionId: string;
  authenticated: boolean;
  error?: string;
}

export interface Session {
  id: string;
  hospitalUserId: number;
  createdAt: Date;
  lastActivity: Date;
  messageCount: number;
}


export interface Message {
  id: string;
  text: string;
  sender: 'user' | 'bot';
  timestamp: Date;
  kind?: 'text' | 'doctors-carousel' | 'doctor-detail' | 'appointments-carousel';
  data?: any;
  file?: File; // Added file support
}

export interface ChatSession {
  sessionId: string;
  hospitalUserId: number;
  startedAt: Date;
  lastMessageAt: Date;
}
