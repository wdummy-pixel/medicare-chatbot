/**
 * Authentication Types
 */

export interface PatientData {
  id: number;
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
  created_at?: string;
  updated_at?: string;
}

export interface LoginRequest {
  email: string;
  hospitalUserId: number;
}

export interface RegisterRequest {
  hospitalUserId: number;
  first_name: string;
  last_name: string;
  email: string;
  phone: string;
  date_of_birth: string;
  gender: 'Male' | 'Female' | 'Other';
  address?: string;
  blood_group?: string;
  medical_history?: string;
}

export interface AuthResponse {
  success: boolean;
  message?: string;
  token?: string;
  patient?: PatientData;
  patient_id?: number;
}

export interface VerifyResponse {
  success: boolean;
  authenticated: boolean;
  patient?: {
    patient_id: number;
    email: string;
    hospital_user_id: number;
    first_name: string;
    last_name: string;
    phone: string;
  };
  message?: string;
}

/**
 * Auth Types - Updated
 */

export interface User {
  patient_id: number;
  hospital_user_id: number;
  first_name: string;
  last_name: string;
  email: string;
  phone: string;
  date_of_birth?: string;
  gender?: string;
  address?: string;
}

export interface LoginRequest {
  email: string;
  password: string;
  hospital_user_id: number;
}

export interface LoginResponse {
  success: boolean;
  token: string;
  user: User;
  message?: string;
}

export interface RegisterResponse {
  success: boolean;
  token: string;
  user: User;
  message?: string;
}
