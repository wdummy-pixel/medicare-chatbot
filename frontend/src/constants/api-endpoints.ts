/**
 * API Endpoints Configuration
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8100';

export const API_ENDPOINTS = {
  // Base URL
  BASE_URL: API_BASE_URL,
  
  // Authentication
  AUTH: {
    LOGIN: `${API_BASE_URL}/api/patient/login`,
    REGISTER: `${API_BASE_URL}/api/patient/register`,
    VERIFY: `${API_BASE_URL}/api/patient/verify`,
    LOGOUT: `${API_BASE_URL}/api/patient/logout`,
  },
  
  // Chat
  CHAT: `${API_BASE_URL}/chat`,
  
  // Patients
  PATIENTS: {
    ME: `${API_BASE_URL}/api/patients/me`,
    UPDATE: `${API_BASE_URL}/api/patients/me`,
  },
  
  // Appointments
  APPOINTMENTS: {
    MY_APPOINTMENTS: `${API_BASE_URL}/api/appointments/my-appointments`,
    GET: (id: number) => `${API_BASE_URL}/api/appointments/${id}`,
    CANCEL: (id: number) => `${API_BASE_URL}/api/appointments/${id}/cancel`,
  },

   WIDGET: {
    CONFIG: (hospitalUserId: number) => `${API_BASE_URL}/api/widget/config/${hospitalUserId}`,
    CONVERSATIONS: (hospitalUserId: number) => `${API_BASE_URL}/api/widget/conversations/${hospitalUserId}`,
  },
  
  // Doctors
  DOCTORS: {
    SEARCH: `${API_BASE_URL}/api/doctors/search`,
    GET: (id: number) => `${API_BASE_URL}/api/doctors/${id}`,
    ALL: `${API_BASE_URL}/api/doctors`,
  },
  
  // Health
  HEALTH: `${API_BASE_URL}/health`,
  SESSIONS: `${API_BASE_URL}/sessions`,
} as const;
