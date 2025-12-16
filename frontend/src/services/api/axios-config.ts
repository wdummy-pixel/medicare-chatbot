/**
 * Axios Configuration
 */

import axios, { AxiosError, InternalAxiosRequestConfig } from 'axios';
import { API_ENDPOINTS } from '@/constants/api-endpoints';
import { storage } from '@/services/utils/storage';
import { STORAGE_KEYS } from '@/constants/storage-keys';

// Create axios instance
export const axiosInstance = axios.create({
  baseURL: API_ENDPOINTS.BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add JWT token
axiosInstance.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    const token = storage.get<string>(STORAGE_KEYS.JWT_TOKEN);
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error: AxiosError) => {
    return Promise.reject(error);
  }
);

// Response interceptor - Handle errors
axiosInstance.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      storage.remove(STORAGE_KEYS.JWT_TOKEN);
      storage.remove(STORAGE_KEYS.PATIENT_DATA);
    }

    return Promise.reject(error);
  }
);
