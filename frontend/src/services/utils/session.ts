/**
 * Session Management Utilities
 * Keeps session ID persistent across "New Chat" clicks
 */
import { generateId } from '@/lib/utils';
import { storage } from './storage';
import { STORAGE_KEYS, SESSION_TTL_MINUTES } from '@/constants/storage-keys';

export const sessionUtils = {
  /**
   * Get or create session ID
   * ONLY creates new ID if none exists or expired
   */
  getOrCreateSessionId(): string {
    const existingSessionId = storage.get<string>(STORAGE_KEYS.CHAT_SESSION_ID);
    const sessionTimestamp = storage.get<number>(STORAGE_KEYS.CHAT_SESSION_TIMESTAMP);

    // Check if session exists and is not expired
    if (existingSessionId && sessionTimestamp) {
      const elapsed = Date.now() - sessionTimestamp;
      const ttlMs = SESSION_TTL_MINUTES * 60 * 1000;
      
      if (elapsed < ttlMs) {
        return existingSessionId;
      }
    }

    // Create new session ONLY if none exists or expired
    const newSessionId = generateId();
    storage.set(STORAGE_KEYS.CHAT_SESSION_ID, newSessionId);
    storage.set(STORAGE_KEYS.CHAT_SESSION_TIMESTAMP, Date.now());
    
    return newSessionId;
  },

  /**
   * Update session timestamp (keep session alive)
   */
  updateSessionTimestamp(): void {
    storage.set(STORAGE_KEYS.CHAT_SESSION_TIMESTAMP, Date.now());
  },

  /**
   * Clear only messages, KEEP session ID
   */
  clearMessagesOnly(): void {
    storage.remove(STORAGE_KEYS.CHAT_MESSAGES);
    storage.remove(STORAGE_KEYS.CHAT_MESSAGES_TIMESTAMP);
    // ✅ DO NOT remove session ID!
  },

  /**
   * Clear entire session (use only on logout)
   */
  clearSession(): void {
    storage.remove(STORAGE_KEYS.CHAT_SESSION_ID);
    storage.remove(STORAGE_KEYS.CHAT_SESSION_TIMESTAMP);
    storage.remove(STORAGE_KEYS.CHAT_MESSAGES);
    storage.remove(STORAGE_KEYS.CHAT_MESSAGES_TIMESTAMP);
  },
};
