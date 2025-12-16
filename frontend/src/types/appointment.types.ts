/**
 * Appointment Types
 */

export interface Appointment {
  id: number;
  hospital_user_id: number;
  patient_id: number;
  doctor_id: number;
  date: string;
  time: string;
  type: 'In-Person' | 'Video' | 'Phone';
  status: 'scheduled' | 'confirmed' | 'completed' | 'cancelled';
  reason?: string;
  notes?: string;
  doctorName?: string;
  specialization?: string;
  doctor_phone?: string;
  patientName?: string;
  created_at?: string;
  updated_at?: string;
}

export interface CreateAppointmentRequest {
  hospitalUserId: number;
  patientId: number;
  doctorId: number;
  appointmentDate: string;
  appointmentTime: string;
  consultationType: 'In-Person' | 'Video' | 'Phone';
  reason?: string;
  notes?: string;
}

export interface AppointmentResponse {
  success: boolean;
  appointment?: Appointment;
  appointments?: Appointment[];
  count?: number;
  message?: string;
}
