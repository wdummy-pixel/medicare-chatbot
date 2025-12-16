/**
 * Application Configuration
 */ 

export const APP_CONFIG = {
  // Widget Settings
  API_BASE_URL: import.meta.env.VITE_API_BASE_URL,
  HOSPITAL_USER_ID: parseInt(import.meta.env.VITE_HOSPITAL_USER_ID),
  
  // File Upload
  MAX_FILE_SIZE_MB: 10,
  ALLOWED_FILE_TYPES: ['.pdf', '.txt', '.jpg', '.png'],

  DEFAULT_CONFIG: {
    chatbotName: 'Medicare Assistant',
    primaryColor: '#1a8cff',
    secondaryColor: '#f0f9ff',
    welcomeMessage: 'Hi! How can I help you today?',
    position: 'bottom-right'
  }
} 
