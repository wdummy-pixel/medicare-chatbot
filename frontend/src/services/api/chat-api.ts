/**
 * Chat API Client
 */
import { axiosInstance } from './axios-config';
import { API_ENDPOINTS } from '@/constants/api-endpoints';
import { ChatRequest, ChatResponse } from '@/types/chat.types';

export const chatApi = {
  sendMessage: async (data: ChatRequest): Promise<ChatResponse> => {
    const formData = new FormData();
    formData.append('text', data.text);
    formData.append('sessionId', data.sessionId);
    formData.append('hospitalUserId', data.hospitalUserId.toString());
    
    // ✅ Add forceNewConversation flag
    if (data.forceNewConversation) {
      formData.append('forceNewConversation', 'true');
    }
    
    if (data.file) {
      formData.append('file', data.file);
    }
    
    const response = await axiosInstance.post<ChatResponse>('/chat', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },
  
  // ✅ FIXED: closeSession is now at the same level as sendMessage
  closeSession: async (sessionId: string, hospitalUserId: number) => {
    try {
      const response = await axiosInstance.post('/close-session', {
        sessionId,
        hospitalUserId
      });
      return response.data;
    } catch (error) {
      console.error('Failed to close session:', error);
      throw error;
    }
  }
};
