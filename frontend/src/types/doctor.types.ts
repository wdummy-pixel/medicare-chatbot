/**
 * Doctor Types
 */

export interface Doctor {
  id: number;
  hospital_user_id: number;
  name: string;
  specialization: string;
  experience: number;
  qualification: string;
  consultation_type: 'Online' | 'In-Person' | 'Both';
  contact_number: string;
  email: string;
  available_days?: string[];
  available_time?: string;
  fee: number;
  created_at?: string;
}

export interface DoctorSearchParams {
  hospital_user_id: number;
  specialization?: string;
  consultation_type?: string;
  limit?: number;
}

export interface DoctorResponse {
  success: boolean;
  doctor?: Doctor;
  doctors?: Doctor[];
  count?: number;
  message?: string;
}
