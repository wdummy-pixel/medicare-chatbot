/**
 * Doctor Card Mini Component
 */

import { Doctor } from "@/types/doctor.types";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Stethoscope, Clock, DollarSign } from "lucide-react";

interface DoctorCardMiniProps {
  doctor: Doctor;
  onClick?: () => void;
}

export function DoctorCardMini({ doctor, onClick }: DoctorCardMiniProps) {
  return (
    <Card
      className="hover:shadow-md transition-shadow cursor-pointer"
      onClick={onClick}
    >
      <CardContent className="p-4">
        <div className="flex items-start gap-3">
          <div className="h-12 w-12 rounded-full bg-primary/10 flex items-center justify-center flex-shrink-0">
            <Stethoscope className="h-6 w-6 text-primary" />
          </div>

          <div className="flex-1 min-w-0">
            <h4 className="font-semibold text-gray-900 truncate">
              {doctor.name}
            </h4>
            <p className="text-sm text-gray-600 truncate">
              {doctor.specialization}
            </p>

            <div className="flex items-center gap-4 mt-2 text-xs text-gray-500">
              <div className="flex items-center gap-1">
                <Clock className="h-3 w-3" />
                <span>{doctor.experience}y exp</span>
              </div>
              <div className="flex items-center gap-1">
                <DollarSign className="h-3 w-3" />
                <span>₹{doctor.fee}</span>
              </div>
            </div>

            <div className="mt-2">
              <Badge variant="secondary" className="text-xs">
                {doctor.consultation_type}
              </Badge>
            </div>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
