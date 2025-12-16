/**
 * Auth Store - Updated with User and Loading
 */

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { PatientData } from '@/types/auth.types';

// Use PatientData from auth.types, but add patient_id as alias for id
export interface User {
  id: number;
  patient_id: number; // Computed from id
  hospital_user_id: number;
  first_name: string;
  last_name: string;
  email: string;
  phone: string;
  date_of_birth?: string;
  gender?: 'Male' | 'Female' | 'Other';
  address?: string;
  blood_group?: string;
  medical_history?: string;
}

interface AuthState {
  isAuthenticated: boolean;
  user: User | null;
  token: string | null;
  loading: boolean;
  login: (user: PatientData, token: string) => void;
  logout: () => void;
  setUser: (user: User) => void;
  setLoading: (loading: boolean) => void;
}

// Helper function to convert PatientData to User
const patientDataToUser = (patient: PatientData): User => ({
  ...patient,
  patient_id: patient.id, // Map id to patient_id
});

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      isAuthenticated: false,
      user: null,
      token: null,
      loading: false,
      login: (patient: PatientData, token: string) => {
        set({
          isAuthenticated: true,
          user: patientDataToUser(patient),
          token,
          loading: false,
        });
      },
      logout: () => {
        set({
          isAuthenticated: false,
          user: null,
          token: null,
          loading: false,
        });
      },
      setUser: (user: User) => {
        set({ user });
      },
      setLoading: (loading: boolean) => {
        set({ loading });
      },
    }),
    {
      name: 'auth-storage',
    }
  )
);
