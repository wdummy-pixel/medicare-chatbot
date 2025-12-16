/**
 * Chat Message Component - Fit Content Width for User Messages
 */
import { Message } from "@/types/chat.types";
import { Bot, User } from "lucide-react";
import { DoctorsCarousel } from "@/components/doctors/DoctorsCarousel";
import { AppointmentsList } from "@/components/appointments/AppointmentsList";
import { DoctorCardDetail } from "@/components/doctors/DoctorCardDetail";
import { useWidgetConfig } from "@/hooks/useWidgetConfig";

interface ChatMessageProps {
  message: Message;
}

export function ChatMessage({ message }: ChatMessageProps) {
  const isBot = message.sender === "bot";
  const { config } = useWidgetConfig();

  const renderMessageContent = () => {
    switch (message.kind) {
      case "doctors-carousel":
        return <DoctorsCarousel doctors={message.data || []} />;

      case "appointments-carousel":
        return <AppointmentsList appointments={message.data || []} />;

      case "doctor-detail":
        return <DoctorCardDetail doctor={message.data} />;

      default:
        return (
          <div
            className={`rounded-2xl px-4 py-3 ${
              isBot ? "bg-muted text-foreground" : "text-primary-foreground"
            }`}
            style={
              !isBot ? { backgroundColor: config.primaryColor } : undefined
            }
          >
            <p className="text-base whitespace-pre-wrap break-words">
              {message.text}
            </p>
          </div>
        );
    }
  };

  return (
    <div className={`flex gap-3 ${isBot ? "justify-start" : "justify-end"}`}>
      {/* Bot Avatar */}
      {isBot && (
        <div className="w-8 h-8 rounded-full flex items-center border-[1px] border-primary justify-center flex-shrink-0 mt-1 overflow-hidden">
          {config.botIcon ? (
            <img
              src={config.botIcon}
              alt="Bot"
              className="w-full h-full object-cover"
            />
          ) : (
            <div
              className="w-full h-full flex items-center justify-center"
              style={{ backgroundColor: `${config.primaryColor}20` }}
            >
              <Bot className="w-5 h-5" style={{ color: config.primaryColor }} />
            </div>
          )}
        </div>
      )}

      {/* Message Content */}
      <div
        className={`flex flex-col gap-1  ${
          isBot ? "items-start max-w-[85%]" : "items-end max-w-[85%]"
        }`}
      >
        {renderMessageContent()}

        <span className="text-xs text-muted-foreground px-2">
          {new Date(message.timestamp).toLocaleTimeString([], {
            hour: "2-digit",
            minute: "2-digit",
          })}
        </span>
      </div>

      {/* User Avatar */}
      {!isBot && (
        <div
          className="w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 mt-1"
          style={{ backgroundColor: `${config.primaryColor}20` }}
        >
          <User className="w-5 h-5" style={{ color: config.primaryColor }} />
        </div>
      )}
    </div>
  );
}
