/**
 * Doctor API Client
 */

import { axiosInstance } from './axios-config';
import { API_ENDPOINTS } from '@/constants/api-endpoints';
import { DoctorResponse, DoctorSearchParams } from '@/types/doctor.types';

export const doctorApi = {
  /**
   * Search doctors
   */
  async searchDoctors(params: DoctorSearchParams): Promise<DoctorResponse> {
    const response = await axiosInstance.get<DoctorResponse>(
      API_ENDPOINTS.DOCTORS.SEARCH,
      { params }
    );
    return response.data;
  },

  /**
   * Get doctor by ID
   */
  async getDoctor(id: number, hospitalUserId: number): Promise<DoctorResponse> {
    const response = await axiosInstance.get<DoctorResponse>(
      API_ENDPOINTS.DOCTORS.GET(id),
      { params: { hospital_user_id: hospitalUserId } }
    );
    return response.data;
  },

  /**
   * Get all doctors
   */
  async getAllDoctors(hospitalUserId: number): Promise<DoctorResponse> {
    const response = await axiosInstance.get<DoctorResponse>(
      API_ENDPOINTS.DOCTORS.ALL,
      { params: { hospital_user_id: hospitalUserId } }
    );
    return response.data;
  },
};
