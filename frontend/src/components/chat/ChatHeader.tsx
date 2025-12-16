/**
 * Chat Header Component - With Dynamic Bot Icon
 */
import {
  X,
  RotateCcw,
  Maximize2,
  User,
  LogOut,
  Minimize2,
  Bot,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAuthStore } from "@/store/authStore";
import { WidgetConfig } from "@/hooks/useWidgetConfig";

interface ChatHeaderProps {
  config: WidgetConfig;
  onClose: () => void;
  onOpenAuth: () => void;
  onNewSession: () => void;
  onToggleFullScreen?: () => void;
  isFullScreen?: boolean;
}

export function ChatHeader({
  config,
  onClose,
  onOpenAuth,
  onNewSession,
  onToggleFullScreen,
  isFullScreen,
}: ChatHeaderProps) {
  const { user, isAuthenticated, logout } = useAuthStore();

  const handleLogout = () => {
    logout();
    onNewSession();
  };

  // ✅ Helper function to get user display name
  const getUserName = () => {
    if (!user) return "User";
    return user.first_name || user.email?.split("@")[0] || "User";
  };

  return (
    <div
      className="flex items-center justify-between px-6 py-4 border-b"
      style={{ backgroundColor: config.primaryColor }}
    >
      <div className="flex items-center gap-3">
        {/* Dynamic Bot Icon */}
        <div className="w-10 h-10 rounded-full flex items-center justify-center overflow-hidden bg-white/20">
          {config.botIcon ? (
            <img
              src={config.botIcon}
              alt={config.chatbotName}
              className="w-full h-full object-cover"
            />
          ) : (
            <Bot className="w-6 h-6 text-white" />
          )}
        </div>

        <div className="text-white">
          <h2 className="font-semibold text-lg">{config.chatbotName}</h2>
          <p className="text-xs text-white/80">
            {/* ✅ Fixed: Use first_name instead of name */}
            {isAuthenticated ? `Hi, ${getUserName()}` : "Online"}
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2">
        {/* Authentication Button */}
        {!isAuthenticated ? (
          <Button
            variant="ghost"
            size="icon"
            onClick={onOpenAuth}
            className="text-white hover:bg-white/20"
            title="Login / Register"
          >
            <User className="h-5 w-5" />
          </Button>
        ) : (
          <Button
            variant="ghost"
            size="icon"
            onClick={handleLogout}
            className="text-white hover:bg-white/20"
            title="Logout"
          >
            <LogOut className="h-5 w-5" />
          </Button>
        )}

        {/* New Session Button */}
        <Button
          variant="ghost"
          size="icon"
          onClick={onNewSession}
          className="text-white hover:bg-white/20"
          title="Start New Conversation"
        >
          <RotateCcw className="h-5 w-5" />
        </Button>

        {/* Fullscreen Toggle */}
        {onToggleFullScreen && (
          <Button
            variant="ghost"
            size="icon"
            onClick={onToggleFullScreen}
            className="text-white hover:bg-white/20"
            title={isFullScreen ? "Exit Fullscreen" : "Fullscreen"}
          >
            {isFullScreen ? (
              <Minimize2 className="h-5 w-5" />
            ) : (
              <Maximize2 className="h-5 w-5" />
            )}
          </Button>
        )}

        {/* Close Button */}
        <Button
          variant="ghost"
          size="icon"
          onClick={onClose}
          className="text-white hover:bg-white/20"
          title="Close"
        >
          <X className="h-5 w-5" />
        </Button>
      </div>
    </div>
  );
}
