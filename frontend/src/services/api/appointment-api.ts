/**
 * Appointment API Client
 */

import { axiosInstance } from './axios-config';
import { API_ENDPOINTS } from '@/constants/api-endpoints';
import { AppointmentResponse } from '@/types/appointment.types';

export const appointmentApi = {
  /**
   * Get my appointments
   */
  async getMyAppointments(status?: string): Promise<AppointmentResponse> {
    const params = status ? { status } : {};
    const response = await axiosInstance.get<AppointmentResponse>(
      API_ENDPOINTS.APPOINTMENTS.MY_APPOINTMENTS,
      { params }
    );
    return response.data;
  },

  /**
   * Get appointment by ID
   */
  async getAppointment(id: number): Promise<AppointmentResponse> {
    const response = await axiosInstance.get<AppointmentResponse>(
      API_ENDPOINTS.APPOINTMENTS.GET(id)
    );
    return response.data;
  },

  /**
   * Cancel appointment
   */
  async cancelAppointment(id: number): Promise<AppointmentResponse> {
    const response = await axiosInstance.put<AppointmentResponse>(
      API_ENDPOINTS.APPOINTMENTS.CANCEL(id)
    );
    return response.data;
  },
};
