/**
 * Chat Store - Updated with clearMessages
 */

import { create } from 'zustand';

interface ChatState {
  isOpen: boolean;
  unreadCount: number;
  toggleChat: () => void;
  openChat: () => void;
  closeChat: () => void;
  incrementUnread: () => void;
  resetUnread: () => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  isOpen: false,
  unreadCount: 0,

  toggleChat: () =>
    set((state) => ({
      isOpen: !state.isOpen,
      unreadCount: !state.isOpen ? 0 : state.unreadCount,
    })),

  openChat: () => set({ isOpen: true, unreadCount: 0 }),

  closeChat: () => set({ isOpen: false }),

  incrementUnread: () =>
    set((state) => ({
      unreadCount: state.isOpen ? state.unreadCount : state.unreadCount + 1,
    })),

  resetUnread: () => set({ unreadCount: 0 }),

  clearMessages: () => {
    // Dispatch custom event for useMessages hook to listen
    window.dispatchEvent(new CustomEvent('clearChatMessages'));
  },
}));
