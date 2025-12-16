/**
 * LocalStorage Keys
 */

export const STORAGE_KEYS = {
  // Authentication
  JWT_TOKEN: 'jwt_token',
  PATIENT_DATA: 'patient_data',
  
  // Chat
  CHAT_MESSAGES: 'chat_messages',
  CHAT_MESSAGES_TIMESTAMP: 'chat_messages_timestamp',
  CHAT_SESSION_ID: 'chat_session_id',
  CHAT_SESSION_TIMESTAMP: 'chat_session_timestamp',
  CHAT_HAS_INTERACTED: 'chat_has_interacted',
  
  // Appointments
  PENDING_BOOKING: 'pending_booking',
  
  // Config
  HOSPITAL_USER_ID: 'hospital_user_id',
} as const;

export const SESSION_TTL_MINUTES = 60;



