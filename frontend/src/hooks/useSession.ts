/**
 * useSession Hook
 */
import { useEffect } from 'react';
import { useSessionStore } from '@/store/sessionStore';
import { sessionUtils } from '@/services/utils/session';

export function useSession() {
  const { sessionId, setSessionId } = useSessionStore();

  useEffect(() => {
    const id = sessionUtils.getOrCreateSessionId();
    setSessionId(id);
  }, []);

  const updateSession = () => {
    sessionUtils.updateSessionTimestamp();
  };

  const clearMessagesOnly = () => {
    sessionUtils.clearMessagesOnly();
  };

  const clearSession = () => {
    sessionUtils.clearSession();
    const newId = sessionUtils.getOrCreateSessionId();
    setSessionId(newId);
  };

  return {
    sessionId,
    updateSession,
    clearMessagesOnly,
    clearSession,
  };
}
