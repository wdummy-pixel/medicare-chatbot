/**
 * Patient Types
 */

export interface Patient {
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

export interface UpdatePatientRequest {
  first_name?: string;
  last_name?: string;
  phone?: string;
  address?: string;
  blood_group?: string;
  medical_history?: string;
}

export interface PatientResponse {
  success: boolean;
  patient?: Patient;
  message?: string;
}
