/**
 * Appointment Modal Component
 */

import { Appointment } from "@/types/appointment.types";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { AppointmentCard } from "./AppointmentCard";

interface AppointmentModalProps {
  appointment: Appointment | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onCancel?: (id: number) => void;
}

export function AppointmentModal({
  appointment,
  open,
  onOpenChange,
  onCancel,
}: AppointmentModalProps) {
  if (!appointment) return null;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Appointment Details</DialogTitle>
          <DialogDescription>
            View and manage your appointment
          </DialogDescription>
        </DialogHeader>

        <AppointmentCard appointment={appointment} onCancel={onCancel} />
      </DialogContent>
    </Dialog>
  );
}
