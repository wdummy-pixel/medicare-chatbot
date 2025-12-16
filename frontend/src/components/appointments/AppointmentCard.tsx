/**
 * Appointment Card Component
 */

import { Appointment } from "@/types/appointment.types";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Calendar, Clock, User, Stethoscope, Phone, X } from "lucide-react";
import { formatDate, formatTime } from "@/lib/utils";

interface AppointmentCardProps {
  appointment: Appointment;
  onCancel?: (id: number) => void;
}

export function AppointmentCard({
  appointment,
  onCancel,
}: AppointmentCardProps) {
  const getStatusColor = (status: string) => {
    switch (status) {
      case "scheduled":
        return "bg-blue-100 text-blue-800";
      case "confirmed":
        return "bg-green-100 text-green-800";
      case "completed":
        return "bg-gray-100 text-gray-800";
      case "cancelled":
        return "bg-red-100 text-red-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  return (
    <Card>
      <CardContent className="p-4">
        <div className="flex justify-between items-start mb-3">
          <Badge className={getStatusColor(appointment.status)}>
            {appointment.status}
          </Badge>
          <Badge variant="outline">{appointment.type}</Badge>
        </div>

        <div className="space-y-2">
          <div className="flex items-center gap-2 text-sm">
            <Stethoscope className="h-4 w-4 text-gray-500" />
            <span className="font-medium">{appointment.doctorName}</span>
          </div>

          {appointment.specialization && (
            <div className="flex items-center gap-2 text-sm text-gray-600">
              <User className="h-4 w-4 text-gray-500" />
              <span>{appointment.specialization}</span>
            </div>
          )}

          <div className="flex items-center gap-2 text-sm">
            <Calendar className="h-4 w-4 text-gray-500" />
            <span>{formatDate(appointment.date)}</span>
          </div>

          <div className="flex items-center gap-2 text-sm">
            <Clock className="h-4 w-4 text-gray-500" />
            <span>{formatTime(appointment.time)}</span>
          </div>

          {appointment.doctor_phone && (
            <div className="flex items-center gap-2 text-sm">
              <Phone className="h-4 w-4 text-gray-500" />
              <span>{appointment.doctor_phone}</span>
            </div>
          )}

          {appointment.reason && (
            <div className="mt-3 p-2 bg-gray-50 rounded text-sm">
              <p className="text-gray-700">{appointment.reason}</p>
            </div>
          )}
        </div>

        {onCancel &&
          appointment.status !== "cancelled" &&
          appointment.status !== "completed" && (
            <Button
              variant="destructive"
              size="sm"
              className="w-full mt-4"
              onClick={() => onCancel(appointment.id)}
            >
              <X className="h-4 w-4 mr-2" />
              Cancel Appointment
            </Button>
          )}
      </CardContent>
    </Card>
  );
}
