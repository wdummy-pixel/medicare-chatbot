/**
 * Authentication API Client
 */

import { axiosInstance } from './axios-config';
import { API_ENDPOINTS } from '@/constants/api-endpoints';
import {
  LoginRequest,
  RegisterRequest,
  AuthResponse,
  VerifyResponse,
} from '@/types/auth.types';

export const authApi = {
  /**
   * Login patient
   */
  async login(data: LoginRequest): Promise<AuthResponse> {
    const response = await axiosInstance.post<AuthResponse>(
      API_ENDPOINTS.AUTH.LOGIN,
      data
    );
    return response.data;
  },

  /**
   * Register patient
   */
  async register(data: RegisterRequest): Promise<AuthResponse> {
    const response = await axiosInstance.post<AuthResponse>(
      API_ENDPOINTS.AUTH.REGISTER,
      data
    );
    return response.data;
  },

  /**
   * Verify JWT token
   */
  async verify(): Promise<VerifyResponse> {
    const response = await axiosInstance.get<VerifyResponse>(
      API_ENDPOINTS.AUTH.VERIFY
    );
    return response.data;
  },

  /**
   * Logout patient
   */
  async logout(): Promise<{ success: boolean; message: string }> {
    const response = await axiosInstance.post(API_ENDPOINTS.AUTH.LOGOUT);
    return response.data;
  },
};
