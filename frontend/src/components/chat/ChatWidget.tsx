/**
 * Chat Widget Component - Hide Quick Actions After First Message
 */
import { MessageCircle, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ChatHeader } from "./ChatHeader";
import { ChatMessages } from "./ChatMessages";
import { QuickActions } from "./QuickActions";
import { ChatInput } from "./ChatInput";
import { useChatStore } from "@/store/chatStore";
import { useChat } from "@/hooks/useChat";
import { UserAuthModal } from "@/components/auth/UserAuthModal";
import { useState } from "react";
import { useWidgetConfig } from "@/hooks/useWidgetConfig";

export function ChatWidget() {
  const { isOpen, toggleChat } = useChatStore();
  const { config, loading } = useWidgetConfig();
  const {
    messages,
    isLoading,
    showAuthModal,
    setShowAuthModal,
    sendMessage,
    startNewSession,
  } = useChat();
  const [isFullScreen, setIsFullScreen] = useState(false);

  const toggleFullScreen = () => {
    setIsFullScreen(!isFullScreen);
  };

  // ✅ Check if user has sent any messages (more than just the welcome message)
  const hasUserMessages = messages.some((msg) => msg.sender === "user");

  // Show loading state
  if (loading) {
    return (
      <div className="fixed bottom-6 right-6 z-[10000]">
        <div className="w-14 h-14 rounded-full bg-primary flex items-center justify-center shadow-lg">
          <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-white"></div>
        </div>
      </div>
    );
  }

  return (
    <>
      {/* Chat Window - Only show when open */}
      {isOpen && (
        <div
          className={
            isFullScreen
              ? "fixed inset-0 w-full h-full bg-background flex flex-col z-[9999] animate-in fade-in-0 zoom-in-95"
              : "fixed bottom-24 right-6 w-[500px] h-[650px] max-h-[calc(100vh-8rem)] max-w-[calc(100vw-2rem)] bg-background border border-border rounded-2xl shadow-2xl flex flex-col overflow-hidden z-[9999] animate-in slide-in-from-bottom-5 slide-in-from-right-5 duration-300"
          }
        >
          <ChatHeader
            config={config}
            onClose={toggleChat}
            onOpenAuth={() => setShowAuthModal(true)}
            onNewSession={startNewSession}
            onToggleFullScreen={toggleFullScreen}
            isFullScreen={isFullScreen}
          />

          <div className="flex-1 overflow-hidden flex flex-col">
            <ChatMessages messages={messages} isLoading={isLoading} />

            {/* ✅ Only show Quick Actions if no user messages yet */}
            {!hasUserMessages && <QuickActions onActionClick={sendMessage} />}
          </div>

          <ChatInput onSendMessage={sendMessage} disabled={isLoading} />

          {showAuthModal && (
            <UserAuthModal
              isOpen={showAuthModal}
              onClose={() => setShowAuthModal(false)}
            />
          )}
        </div>
      )}

      {/* Floating Button - Always Visible */}
      <Button
        onClick={toggleChat}
        className="fixed bottom-6 right-6 !w-14 !h-14 !min-w-[3.5rem] !min-h-[3.5rem] !max-w-[3.5rem] !max-h-[3.5rem] rounded-full bg-primary text-primary-foreground hover:bg-primary/90 shadow-lg hover:scale-110 transition-all duration-300 z-[10000] flex items-center justify-center p-0"
        aria-label={isOpen ? "Close chat" : "Open chat"}
      >
        <div
          className={`transition-all duration-300 ${
            isOpen ? "rotate-90" : "rotate-0"
          }`}
        >
          {isOpen ? (
            <X className="!w-6 !h-6" />
          ) : (
            <MessageCircle className="!w-6 !h-6" />
          )}
        </div>
      </Button>
    </>
  );
}
