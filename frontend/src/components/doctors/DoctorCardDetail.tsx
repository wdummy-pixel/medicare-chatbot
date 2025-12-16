/**
 * Doctor Card Detail Component
 */

import { Doctor } from "@/types/doctor.types";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Stethoscope,
  GraduationCap,
  Clock,
  DollarSign,
  MapPin,
  Phone,
  Mail,
  Calendar,
} from "lucide-react";

interface DoctorCardDetailProps {
  doctor: Doctor;
  onBookAppointment?: () => void;
}

export function DoctorCardDetail({
  doctor,
  onBookAppointment,
}: DoctorCardDetailProps) {
  return (
    <Card className="w-full">
      <CardHeader>
        <div className="flex items-start gap-4">
          <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
            <Stethoscope className="h-8 w-8 text-primary" />
          </div>
          <div className="flex-1">
            <CardTitle className="text-xl">{doctor.name}</CardTitle>
            <p className="text-gray-600 mt-1">{doctor.specialization}</p>
            <div className="flex gap-2 mt-2">
              <Badge variant="secondary">{doctor.consultation_type}</Badge>
            </div>
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="grid grid-cols-2 gap-4">
          <div className="flex items-center gap-2 text-sm">
            <GraduationCap className="h-4 w-4 text-gray-500" />
            <span className="text-gray-700">{doctor.qualification}</span>
          </div>

          <div className="flex items-center gap-2 text-sm">
            <Clock className="h-4 w-4 text-gray-500" />
            <span className="text-gray-700">{doctor.experience} years exp</span>
          </div>

          <div className="flex items-center gap-2 text-sm">
            <DollarSign className="h-4 w-4 text-gray-500" />
            <span className="text-gray-700">₹{doctor.fee} consultation</span>
          </div>

          {doctor.available_time && (
            <div className="flex items-center gap-2 text-sm">
              <Calendar className="h-4 w-4 text-gray-500" />
              <span className="text-gray-700">{doctor.available_time}</span>
            </div>
          )}
        </div>

        <div className="pt-4 border-t space-y-2">
          <div className="flex items-center gap-2 text-sm">
            <Phone className="h-4 w-4 text-gray-500" />
            <span className="text-gray-700">{doctor.contact_number}</span>
          </div>

          <div className="flex items-center gap-2 text-sm">
            <Mail className="h-4 w-4 text-gray-500" />
            <span className="text-gray-700">{doctor.email}</span>
          </div>
        </div>

        {onBookAppointment && (
          <Button onClick={onBookAppointment} className="w-full">
            Book Appointment
          </Button>
        )}
      </CardContent>
    </Card>
  );
}
