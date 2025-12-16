/**
 * useAuth Hook - Fixed
 */

import { useEffect } from 'react';
import { useAuthStore } from '@/store/authStore';
import { authApi } from '@/services/api/auth-api';
import { storage } from '@/services/utils/storage';
import { STORAGE_KEYS } from '@/constants/storage-keys';
import { LoginRequest, RegisterRequest } from '@/types/auth.types';
import { toast } from 'sonner';

export function useAuth() {
  const { user, token, isAuthenticated, loading, login, logout, setLoading } = useAuthStore();

  // Verify token on mount
  useEffect(() => {
    const verifyToken = async () => {
      const savedToken = storage.get(STORAGE_KEYS.JWT_TOKEN) as string | null;
      if (savedToken) {
        try {
          setLoading(true);
          const response = await authApi.verify();
          if (response.success && response.authenticated && response.patient) {
            // Convert VerifyResponse patient to PatientData
            const patientData = {
              id: response.patient.patient_id,
              hospital_user_id: response.patient.hospital_user_id,
              first_name: response.patient.first_name,
              last_name: response.patient.last_name,
              email: response.patient.email,
              phone: response.patient.phone,
            };
            login(patientData, savedToken);
          } else {
            logout();
          }
        } catch (error) {
          console.error('Token verification failed:', error);
          logout();
        } finally {
          setLoading(false);
        }
      } else {
        setLoading(false);
      }
    };

    verifyToken();
  }, []);

  const handleLogin = async (data: LoginRequest) => {
    try {
      setLoading(true);
      const response = await authApi.login(data);
      if (response.success && response.token && response.patient) {
        login(response.patient, response.token);
        toast.success('Login successful!');
        return { success: true };
      } else {
        toast.error(response.message || 'Login failed');
        return { success: false, message: response.message };
      }
    } catch (error: any) {
      const message = error.response?.data?.message || 'Login failed';
      toast.error(message);
      return { success: false, message };
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (data: RegisterRequest) => {
    try {
      setLoading(true);
      const response = await authApi.register(data);
      if (response.success && response.token && response.patient) {
        login(response.patient, response.token);
        toast.success('Registration successful!');
        return { success: true };
      } else {
        toast.error(response.message || 'Registration failed');
        return { success: false, message: response.message };
      }
    } catch (error: any) {
      const message = error.response?.data?.message || 'Registration failed';
      toast.error(message);
      return { success: false, message };
    } finally {
      setLoading(false);
    }
  };

  return {
    user,
    token,
    isAuthenticated,
    loading,
    login: handleLogin,
    register: handleRegister,
    logout,
  };
}
