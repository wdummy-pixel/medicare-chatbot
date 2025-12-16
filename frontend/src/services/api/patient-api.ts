/**
 * Patient API Client
 */

import { axiosInstance } from './axios-config';
import { API_ENDPOINTS } from '@/constants/api-endpoints';
import { PatientResponse, UpdatePatientRequest } from '@/types/patient.types';

export const patientApi = {
  /**
   * Get current patient info
   */
  async getMe(): Promise<PatientResponse> {
    const response = await axiosInstance.get<PatientResponse>(
      API_ENDPOINTS.PATIENTS.ME
    );
    return response.data;
  },

  /**
   * Update current patient
   */
  async updateMe(data: UpdatePatientRequest): Promise<PatientResponse> {
    const response = await axiosInstance.put<PatientResponse>(
      API_ENDPOINTS.PATIENTS.UPDATE,
      data
    );
    return response.data;
  },
};
