/**
 * Quick Actions Component - With Icons
 */

import { Button } from "@/components/ui/button";
import { Search, Calendar, Stethoscope, AlertCircle } from "lucide-react";

interface QuickActionsProps {
  onActionClick: (text: string) => void;
}

const quickActions = [
  { text: "Find a doctor", icon: Search },
  { text: "Book Appointment", icon: Calendar },
  { text: "Describe symptoms", icon: Stethoscope },
  { text: "Emergency Help", icon: AlertCircle },
];

export function QuickActions({ onActionClick }: QuickActionsProps) {
  return (
    <div className="grid grid-cols-2 gap-2 px-6">
      {quickActions.map((action, index) => {
        const Icon = action.icon;
        return (
          <Button
            key={index}
            variant="outline"
            onClick={() => onActionClick(action.text)}
            className="text-xs h-auto py-2.5 px-3 justify-start text-left font-normal border-primary/20 hover:bg-primary/5 hover:text-primary hover:border-primary/50 transition-all flex items-center gap-2"
          >
            <Icon className="h-4 w-4 text-primary flex-shrink-0" />
            <span>{action.text}</span>
          </Button>
        );
      })}
    </div>
  );
}
