/**
 * Appointment Store (Zustand)
 */

import { create } from 'zustand';
import { Appointment } from '@/types/appointment.types';

interface AppointmentState {
  appointments: Appointment[];
  selectedAppointment: Appointment | null;
  setAppointments: (appointments: Appointment[]) => void;
  setSelectedAppointment: (appointment: Appointment | null) => void;
  addAppointment: (appointment: Appointment) => void;
  updateAppointment: (id: number, updates: Partial<Appointment>) => void;
  removeAppointment: (id: number) => void;
}

export const useAppointmentStore = create<AppointmentState>((set) => ({
  appointments: [],
  selectedAppointment: null,

  setAppointments: (appointments) => set({ appointments }),

  setSelectedAppointment: (appointment) => set({ selectedAppointment: appointment }),

  addAppointment: (appointment) =>
    set((state) => ({ appointments: [...state.appointments, appointment] })),

  updateAppointment: (id, updates) =>
    set((state) => ({
      appointments: state.appointments.map((apt) =>
        apt.id === id ? { ...apt, ...updates } : apt
      ),
    })),

  removeAppointment: (id) =>
    set((state) => ({
      appointments: state.appointments.filter((apt) => apt.id !== id),
    })),
}));
