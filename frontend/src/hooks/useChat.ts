/**
 * useChat Hook - With Dynamic Welcome Message
 */
import { useState, useCallback, useRef } from 'react';
import { chatApi } from '@/services/api/chat-api';
import { useMessages } from './useMessages';
import { useSession } from './useSession';
import { useWidgetConfig } from './useWidgetConfig';
import { APP_CONFIG } from '@/constants/config';
import { parser } from '@/services/utils/parser';
import { toast } from 'sonner';

export function useChat() {
  const [isLoading, setIsLoading] = useState(false);
  const [showAuthModal, setShowAuthModal] = useState(false);
  
  // ✅ Get config for welcome message
  const { config } = useWidgetConfig();
  
  // ✅ Pass welcome message to useMessages
  const { messages, addUserMessage, addBotMessage, clearMessages } = useMessages(config.welcomeMessage);
  const { sessionId, updateSession, clearMessagesOnly } = useSession();
  
  // ✅ Track if we need to force new conversation
  const forceNewConversation = useRef(false);

  const sendMessage = useCallback(
    async (text: string, file?: File) => {
      if (!text.trim() && !file) return;

      addUserMessage(text);
      setIsLoading(true);

      try {
        const response = await chatApi.sendMessage({
          text,
          sessionId,
          hospitalUserId: APP_CONFIG.HOSPITAL_USER_ID,
          file,
          forceNewConversation: forceNewConversation.current,
        });

        // Reset flag after use
        forceNewConversation.current = false;

        updateSession();

        let parsedMessage = response.message;
        if (typeof response.message === 'string') {
          const parsed = parser.parseJson(response.message);
          if (parsed) {
            parsedMessage = parsed;
          }
        }

        if (parser.requiresAuth(parsedMessage)) {
          addBotMessage(
            parsedMessage.message || 'Please login or register to continue.',
            'text'
          );
          setShowAuthModal(true);
          return;
        }

        if (parser.isStructuredData(parsedMessage)) {
          if (parsedMessage.doctors && Array.isArray(parsedMessage.doctors)) {
            addBotMessage(
              'Here are the available doctors:',
              'doctors-carousel',
              parsedMessage.doctors
            );
          } else if (parsedMessage.appointments && Array.isArray(parsedMessage.appointments)) {
            addBotMessage(
              'Here are your appointments:',
              'appointments-carousel',
              parsedMessage.appointments
            );
          } else if (parsedMessage.doctor) {
            addBotMessage(
              'Doctor details:',
              'doctor-detail',
              parsedMessage.doctor
            );
          } else {
            addBotMessage(parser.extractMessage(parsedMessage), 'text');
          }
        } else {
          const messageText = typeof parsedMessage === 'string'
            ? parsedMessage
            : parser.extractMessage(parsedMessage);
          addBotMessage(messageText, 'text');
        }
      } catch (error: any) {
        console.error('Chat error:', error);
        const errorMessage = error.response?.data?.error || 'Failed to send message. Please try again.';
        addBotMessage(errorMessage, 'text');
        toast.error('Failed to send message');
      } finally {
        setIsLoading(false);
      }
    },
    [sessionId, addUserMessage, addBotMessage, updateSession]
  );

  // ✅ Start new conversation - clearMessages now shows welcome message automatically
  const startNewSession = useCallback(async () => {
    try {
      // Close session on backend immediately
      await chatApi.closeSession(sessionId, APP_CONFIG.HOSPITAL_USER_ID);
      
      // Clear frontend state
      clearMessages();
      clearMessagesOnly();
      setShowAuthModal(false);
      forceNewConversation.current = true;
      
      toast.success('Started new conversation');
    } catch (error) {
      console.error('Failed to close session:', error);
      // Still clear frontend even if backend fails
      clearMessages();
      clearMessagesOnly();
      setShowAuthModal(false);
      forceNewConversation.current = true;
    }
  }, [sessionId, clearMessages, clearMessagesOnly]);

  return {
    messages,
    isLoading,
    showAuthModal,
    setShowAuthModal,
    sendMessage,
    clearMessages,
    startNewSession,
  };
}
