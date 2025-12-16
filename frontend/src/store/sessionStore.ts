/**
 * Session Store (Zustand)
 */

import { create } from 'zustand';

interface SessionState {
  sessionId: string;
  hospitalUserId: number;
  setSessionId: (id: string) => void;
  setHospitalUserId: (id: number) => void;
}

export const useSessionStore = create<SessionState>((set) => ({
  sessionId: '',
  hospitalUserId: 1,

  setSessionId: (id) => set({ sessionId: id }),

  setHospitalUserId: (id) => set({ hospitalUserId: id }),
}));
